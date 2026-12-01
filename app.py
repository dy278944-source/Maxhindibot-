import os
from flask import Flask, request, jsonify, render_template_string
from openai import OpenAI

app = Flask(__name__)
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

PAGE = """
<!doctype html>
<html lang="hi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>MAX Hindi AI</title>
  <style>
    body{font-family:Arial,sans-serif;max-width:680px;margin:30px auto;padding:0 14px;background:#f5f5f5}
    h1{color:#222} #chat{background:white;border-radius:12px;padding:14px;min-height:280px}
    .msg{margin:10px 0;padding:10px 12px;border-radius:10px;white-space:pre-wrap}
    .user{background:#e4efff;text-align:right}.bot{background:#eee}
    textarea{width:100%;box-sizing:border-box;margin-top:12px;padding:12px;border-radius:8px}
    button{margin-top:8px;padding:12px 18px;border:0;border-radius:8px;background:#222;color:white}
  </style>
</head>
<body>
  <h1>🤖 MAX हिंदी AI</h1>
  <div id="chat"><div class="msg bot">नमस्ते! मैं MAX हूँ। मुझसे हिंदी में बात करो।</div></div>
  <textarea id="message" rows="3" placeholder="अपना संदेश लिखो..."></textarea>
  <button onclick="sendMessage()">भेजें</button>
  <script>
    async function sendMessage(){
      const box=document.getElementById('message'), text=box.value.trim();
      if(!text) return;
      const chat=document.getElementById('chat');
      chat.innerHTML += '<div class="msg user"></div>';
      chat.lastElementChild.textContent=text;
      box.value='';
      const waiting=document.createElement('div'); waiting.className='msg bot'; waiting.textContent='MAX जवाब लिख रहा है...'; chat.appendChild(waiting);
      try{
        const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text})});
        const data=await r.json();
        waiting.textContent=data.reply || data.error || 'जवाब नहीं मिला।';
      }catch(e){waiting.textContent='कनेक्शन में समस्या आई।';}
      chat.scrollTop=chat.scrollHeight;
    }
  </script>
</body>
</html>
"""

@app.get("/")
def home():
    return render_template_string(PAGE)

@app.post("/chat")
def chat():
    message = (request.json or {}).get("message", "").strip()
    if not message:
        return jsonify(error="कृपया संदेश लिखें।"), 400
    if not os.environ.get("OPENAI_API_KEY"):
        return jsonify(error="सर्वर पर OPENAI_API_KEY सेट नहीं है।"), 500
    try:
        response = client.responses.create(
            model="gpt-4.1-mini",
            instructions="तुम MAX हो। हमेशा सरल, दोस्ताना हिंदी में जवाब दो।",
            input=message
        )
        return jsonify(reply=response.output_text)
    except Exception:
        return jsonify(error="अभी जवाब नहीं मिल पाया। API सेटिंग और बिलिंग जाँचें।"), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
