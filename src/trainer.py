from transformers import Trainer, TrainingArguments

def train_model(model, datasets):

    training_args = TrainingArguments(
        output_dir="./results",
        num_train_epochs=3,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=8
    )

    trainer = Trainer(
        model=model,
        args=training_args
    )

    trainer.train()

    model.save_pretrained("trained_model")