"""Real open-weight models, synthetic notes, local inference on CPU or CUDA."""
import tempfile
from pathlib import Path
import torch
from transformers import AutoTokenizer, AutoModel, AutoModelForSeq2SeqLM
from semantic_rag import VectorNotes

EMBED = "sentence-transformers/all-MiniLM-L6-v2"
GEN = "google/flan-t5-small"

def main():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    torch.set_num_threads(2)
    enc_tok = AutoTokenizer.from_pretrained(EMBED, trust_remote_code=False)
    enc = AutoModel.from_pretrained(EMBED, trust_remote_code=False, use_safetensors=True).to(device).eval()
    gen_tok = AutoTokenizer.from_pretrained(GEN, trust_remote_code=False)
    gen = AutoModelForSeq2SeqLM.from_pretrained(GEN, trust_remote_code=False, use_safetensors=True).to(device).eval()
    @torch.inference_mode()
    def embed(text):
        inputs = enc_tok(text, return_tensors="pt", truncation=True, max_length=256).to(device)
        outputs = enc(**inputs).last_hidden_state
        mask = inputs.attention_mask.unsqueeze(-1)
        return ((outputs*mask).sum(1)/mask.sum(1).clamp(min=1))[0].cpu().tolist()
    @torch.inference_mode()
    def generate(question, context):
        prompt = f"Answer the question using only this context.\nContext: {context}\nQuestion: {question}\nAnswer:"
        inputs=gen_tok(prompt,return_tensors="pt",truncation=True,max_length=512).to(device)
        output=gen.generate(**inputs,max_new_tokens=48,do_sample=False)
        return gen_tok.decode(output[0],skip_special_tokens=True).strip()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)/"notes.db"
        db = VectorNotes(path,embed,EMBED)
        db.add("RECOVERY","The fictional recovery objective for the backup service is four hours.")
        db.add("NETWORK","The fictional network team uses VLAN 208 for test clients.")
        db.add("ACCESS","The fictional administrative access policy requires a review every month.")
        db.close()
        db = VectorNotes(path,embed,EMBED)
        q = "What is the recovery time objective for the backup service?"
        result = db.answer(q,generate,limit=1)
        assert result["sources"] == ["RECOVERY"], result
        assert result["generated"] and result["answer"], result
        assert "four hours" in result["answer"].lower() or "4 hours" in result["answer"].lower(), result
        assert len(embed(q)) == 384
        print(f"Runtime: {device}; embedding model: {EMBED}; dimension: 384")
        print(f"Generator: {GEN}; source: {result['sources']}; answer: {result['answer']}")
        assert db.answer(q,generate,min_score=1.0)["generated"] is False
        db.close()
        print("REAL SEMANTIC RAG: PASSED")
if __name__=="__main__":
    main()
