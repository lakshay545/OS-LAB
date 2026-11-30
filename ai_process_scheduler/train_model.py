"""Train a Random Forest to recommend the best-performing scheduling policy on synthetic workloads."""
from __future__ import annotations
import random
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
from app.scheduler import run_all
from app.recommender import workload_features, MODEL_PATH

def make_workload(rng, count):
    processes=[]
    for i in range(count):
        processes.append({
            "pid":f"P{i+1}",
            "arrival_time":rng.randint(0, max(1,count*2)),
            "burst_time":rng.randint(1,25),
            "priority":rng.randint(1,5)
        })
    return processes

def main():
    rng=random.Random(42)
    X,y=[],[]
    for _ in range(700):
        ps=make_workload(rng,rng.randint(3,12))
        results=run_all(ps, quantum=rng.choice([2,3,4,5,6]))
        # Label the algorithm with the lowest average waiting time for this workload.
        winner=min(results,key=lambda k:(results[k]["averages"]["waiting_time"],
                                         results[k]["averages"]["turnaround_time"]))
        X.append(workload_features(ps)[0]); y.append(winner)
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    model=RandomForestClassifier(n_estimators=180,max_depth=10,random_state=42,class_weight="balanced")
    model.fit(X_train,y_train)
    print(f"Validation accuracy on synthetic holdout: {accuracy_score(y_test,model.predict(X_test)):.3f}")
    joblib.dump(model,MODEL_PATH)
    print(f"Saved model: {MODEL_PATH}")
    print("Note: synthetic-data accuracy is not proof of real-world scheduling performance.")

if __name__=="__main__":
    main()
