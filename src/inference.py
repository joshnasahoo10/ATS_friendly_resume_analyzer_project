import torch
from src.resume_parser import extract_text

def infer_resume(model, tokenizer, resume_path):

    text = extract_text(resume_path)

    inputs = tokenizer(text, return_tensors="pt", truncation=True, padding=True)

    outputs = model(**inputs)

    probs = torch.softmax(outputs.logits, dim=1)

    score = probs[0][1].item()

    # Return a normalized score between 0 and 1 (higher means better match)
    return score