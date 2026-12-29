"""Train the top transformer block and classification head on multilingual seeds."""
import json
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import accuracy_score, f1_score
from src.models.catalog import examples, LANGS

torch.manual_seed(42)
torch.set_num_threads(2)
train, test = examples()
labels = sorted({r[1] for r in train})
name = "distilbert/distilbert-base-multilingual-cased"
tokenizer = AutoTokenizer.from_pretrained(name)
model = AutoModelForSequenceClassification.from_pretrained(
    name, num_labels=len(labels), id2label=dict(enumerate(labels)),
    label2id={label:i for i,label in enumerate(labels)}, use_safetensors=True)
model.distilbert.requires_grad_(False)
model.distilbert.transformer.layer[-1].requires_grad_(True)
optimizer = torch.optim.AdamW([
    {"params": model.distilbert.transformer.layer[-1].parameters(), "lr": 4e-5},
    {"params": list(model.pre_classifier.parameters()) + list(model.classifier.parameters()), "lr": .001}])
rows = train + test
tokens = tokenizer([r[0] for r in rows], padding=True, truncation=True, max_length=40, return_tensors="pt")
y = torch.tensor([labels.index(r[1]) for r in rows])
model.train()
for epoch in range(12):
    for ix in torch.randperm(len(train)).split(16):
        optimizer.zero_grad()
        loss = model(**{k:v[ix] for k,v in tokens.items()}, labels=y[ix]).loss
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.)
        optimizer.step()
    print(epoch, float(loss.detach()), flush=True)
model.eval()
with torch.no_grad():
    pred = torch.cat([model(**{k:v[ix] for k,v in tokens.items()}).logits.argmax(1)
                      for ix in torch.arange(len(train),len(rows)).split(16)])
truth = y[len(train):]
report = {"accuracy": accuracy_score(truth,pred), "macro_f1": f1_score(truth,pred,average="macro")}
for i, lang in enumerate(LANGS):
    report[lang] = accuracy_score(truth[i::3],pred[i::3])
print("CATALOG RESULTS",report)
out = Path("catalog-model")
out.mkdir(exist_ok=True)
# Keep only changed parameters. Reconstruct with the original base revision.
from safetensors.torch import save_file
save_file({n:p.detach().contiguous() for n,p in model.named_parameters() if p.requires_grad},str(out/"adapter.safetensors"))
(out/"results.json").write_text(json.dumps(dict(metrics=report, labels=labels, base=name,
                                              revision=model.config._commit_hash)))
