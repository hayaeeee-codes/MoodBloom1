from pathlib import Path
from collections import Counter

import numpy as np
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier


BASE_DIR = Path(__file__).resolve().parent

FEATURES = [
    "mood",
    "energy",
    "stress",
    "social",
    "sleep",
    "free_time",
]

ACTIVITIES = [
    "Reading",
    "Drawing",
    "Music",
    "Movies",
    "Food",
    "Exercise",
    "Games",
    "Relax",
]

MOODS = {
    1: "Very low",
    2: "Low",
    3: "Okay",
    4: "Good",
    5: "Great",
}

MODEL_VERSION = "teaching-v1"


class MoodModel:
    def __init__(self):
        dataset = pd.read_csv(BASE_DIR / "dataset.csv")

        required = FEATURES + ["activity"]

        if not set(required).issubset(dataset.columns):
            raise ValueError("The teaching dataset has missing columns.")

        if dataset[required].isnull().any().any():
            raise ValueError("The teaching dataset contains missing values.")

        if not set(dataset["activity"]).issubset(ACTIVITIES):
            raise ValueError("Unknown activity in teaching dataset.")

        self.dataset = dataset
        self.x = dataset[FEATURES].astype(float)
        self.y = dataset["activity"]

        self.tree = DecisionTreeClassifier(
            max_depth=5,
            min_samples_leaf=3,
            random_state=42,
        )

        self.forest = RandomForestClassifier(
            n_estimators=150,
            max_depth=8,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=1,
        )

        self.scaler = StandardScaler()

        self.tree.fit(self.x, self.y)
        self.forest.fit(self.x, self.y)

        scaled = self.scaler.fit_transform(self.x)

        self.clusters = KMeans(
            n_clusters=5,
            random_state=42,
            n_init=15,
        )

        labels = self.clusters.fit_predict(scaled)

        self.cluster_activities = {}

        for cluster in range(5):
            matching = self.y[labels == cluster]

            self.cluster_activities[cluster] = (
                matching.value_counts().index[0]
            )

    def predict(self, values, preference="Surprise me"):
        row = pd.DataFrame(
            [{feature: float(values[feature]) for feature in FEATURES}],
            columns=FEATURES,
        )

        tree_result = str(self.tree.predict(row)[0])
        forest_result = str(self.forest.predict(row)[0])

        scaled = self.scaler.transform(row)

        cluster_id = int(self.clusters.predict(scaled)[0])

        cluster_result = str(
            self.cluster_activities[cluster_id]
        )

        votes = Counter([
            forest_result,
            tree_result,
            cluster_result,
        ])

        # Prefer the forest result when all three models disagree.
        ranked = sorted(
            votes,
            key=lambda activity: (
                votes[activity],
                activity == forest_result,
                activity == tree_result,
            ),
            reverse=True,
        )

        prediction = ranked[0]

        if preference in ACTIVITIES:
            recommendation = preference

            explanation = (
                f"You selected {preference.lower()} as your preference. "
                f"The model vote suggested {prediction.lower()}, "
                "but your own choice comes first."
            )
        else:
            recommendation = prediction

            agreement = votes[prediction]

            explanation = (
                f"{agreement} of the 3 teaching-model suggestions "
                f"favored {prediction.lower()}. "
                "The suggestion is based on patterns in fictional examples."
            )

        if float(values["free_time"]) <= 15:
            explanation += (
                " You have limited free time, so try a short version."
            )

        if (
            float(values["energy"]) <= 3
            or float(values["stress"]) >= 8
        ):
            explanation += (
                " A gentle, low-effort option is also available."
            )

        alternatives = []

        for activity in [
            prediction,
            forest_result,
            tree_result,
            cluster_result,
            "Relax",
            "Music",
            "Reading",
        ]:
            if (
                activity != recommendation
                and activity not in alternatives
            ):
                alternatives.append(activity)

        return {
            "recommendation": recommendation,
            "tree_result": tree_result,
            "forest_result": forest_result,
            "cluster_result": cluster_result,
            "cluster_id": cluster_id,
            "explanation": explanation,
            "alternatives": alternatives[:3],
            "model_version": MODEL_VERSION,
        }

    def feature_importance(self):
        return (
            pd.DataFrame({
                "Feature": FEATURES,
                "Importance": np.round(
                    self.forest.feature_importances_ * 100,
                    1,
                ),
            })
            .sort_values("Importance", ascending=False)
        )