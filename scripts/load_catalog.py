"""Offline inference for the optional catalog-model training artifact."""
import json
import sys
from pathlib import Path

import torch
from safetensors.torch import load_file
from transformers import AutoTokenizer, AutoModelForSequenceClassification

folder = Path(sys.argv[1])
cfg = json.loads((folder/"results.json").read_text())
labels=cfg["labels"]
name=cfg["base"]
rev=cfg["revision"]
tokenizer=AutoTokenizer.from_pretrained(name,revision=rev)
model=AutoModelForSequenceClassification.from_pretrained(name,revision=rev,num_labels=len(labels),use_safetensors=True)
weights=load_file(str(folder/"adapter.safetensors"))
expected={n for n,_ in model.named_parameters() if n.startswith(("distilbert.transformer.layer.5.","pre_classifier.","classifier."))}
if set(weights)!=expected:
    raise ValueError("Incomplete or incompatible catalog weights")
model.load_state_dict(weights,strict=False)
model.eval()
with torch.no_grad():
    scores=model(**tokenizer(sys.argv[2],truncation=True,max_length=40,return_tensors="pt")).logits.softmax(-1)[0]
    print([(labels[i],round(scores[i].item(),4)) for i in scores.topk(3).indices.tolist()])
