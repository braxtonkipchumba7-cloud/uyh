from flask import Flask, request, jsonify
from llama_cpp import Llama
import os, threading

app = Flask(__name__)

MODEL_PATH = "./models/deepseek-coder-6.7b-instruct.Q4_K_M.gguf"
llm = None
load_error = None

def load_model():
    global llm, load_error
    try:
        llm = Llama(model_path=MODEL_PATH, n_ctx=4096)
        print("✅ Model loaded successfully")
    except Exception as e:
        load_error = str(e)
        print("❌ Model load failed:", e)

threading.Thread(target=load_model, daemon=True).start()

@app.route("/v1/completions", methods=["POST"])
def completions():
    if load_error:
        return jsonify({"error": load_error}), 500
    if llm is None:
        return jsonify({"error": "model loading..."}), 503

    data = request.json or {}
    prompt = data.get("prompt", "")
    max_tokens = int(data.get("max_tokens", 256))
    temperature = float(data.get("temperature", 0.7))

    try:
        output = llm(prompt, max_tokens=max_tokens, temperature=temperature)
        text = output["choices"][0]["text"]
        return jsonify({
            "id": "cmpl-001",
            "object": "text_completion",
            "choices": [{"text": text, "index": 0}],
            "model": "deepseek-coder-6.7b-instruct"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

