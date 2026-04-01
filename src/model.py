from transformers import AutoModelForSequenceClassification

def load_model():

    model = AutoModelForSequenceClassification.from_pretrained(
        "distilbert-base-uncased",
        num_labels=2
    )

    return model