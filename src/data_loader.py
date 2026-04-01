import pandas as pd
from sklearn.model_selection import train_test_split

def load_data(tokenizer):

    df = pd.read_csv("data/resume_dataset.csv")

    texts = df["resume_text"].tolist()
    labels = df["label"].tolist()

    train_texts, val_texts, train_labels, val_labels = train_test_split(
        texts, labels, test_size=0.2
    )

    train_encodings = tokenizer(train_texts, truncation=True, padding=True)
    val_encodings = tokenizer(val_texts, truncation=True, padding=True)

    datasets = {
        "train_encodings": train_encodings,
        "val_encodings": val_encodings,
        "train_labels": train_labels,
        "val_labels": val_labels
    }

    return datasets