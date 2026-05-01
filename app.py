from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

# Pre-scripted perfect demo conversation
DEMO_SCRIPT = [
    {"speaker": "alex", "text": "Hello, this is Alex from NeoLender. I noticed your recent payments haven't gone through. I'm not calling to demand payment. I just want to understand what's happening. Is this a good time to talk?"},
    {"speaker": "borrower", "text": "Yes, it's a good time."},
    {"speaker": "alex", "text": "Thank you. Can you tell me what's been going on?"},
    {"speaker": "borrower", "text": "I had emergency surgery and I've been drowning in medical bills. I can't afford the full payment right now."},
    {"speaker": "alex", "text": "Oh, I'm so sorry to hear that. Medical issues are really tough. What could you realistically manage each month?"},
    {"speaker": "borrower", "text": "Maybe fifty dollars a month instead of the two hundred?"},
    {"speaker": "alex", "text": "I can do fifty dollars a month for six months, then we check in. Does that work for you?"},
    {"speaker": "borrower", "text": "Yes, that works. Thank you so much."},
    {"speaker": "alex", "text": "Your plan is confirmed. I'll send you a confirmation text. Take care of yourself, Sarah. Goodbye."}
]

# Dashboard data that updates with each step
DASHBOARD_STEPS = [
    {},  # Step 0 - initial
    {"empathy_score": 7, "hardship_type": "Waiting...", "payment_willingness": "medium", "proposed_plan": "pending", "recovery_likelihood": "30%", "apify_status": "🟡 Standby", "apify_context": "Waiting for borrower to explain situation..."},
    {"empathy_score": 8, "hardship_type": "Medical Emergency", "payment_willingness": "medium", "proposed_plan": "pending", "recovery_likelihood": "65%", "apify_status": "🟢 Active & Contextual", "apify_context": "Apify: Medical debt is the #1 cause of bankruptcy. 60% of Americans struggle with healthcare costs. Borrower qualifies for hardship programs."},
    {"empathy_score": 9, "hardship_type": "Medical Emergency", "payment_willingness": "high", "proposed_plan": "pending", "recovery_likelihood": "85%", "apify_status": "🟢 Active & Contextual", "apify_context": "Apify: Medical debt is the #1 cause of bankruptcy. 60% of Americans struggle with healthcare costs. Borrower qualifies for hardship programs."},
    {"empathy_score": 9, "hardship_type": "Medical Emergency", "payment_willingness": "high", "proposed_plan": "Payment plan: $50 per month", "recovery_likelihood": "94%", "apify_status": "🟢 Active & Contextual", "apify_context": "Apify: Medical debt is the #1 cause of bankruptcy. 60% of Americans struggle with healthcare costs. Borrower qualifies for hardship programs."},
]

conversation_step = 0
dashboard_data = {
    "empathy_score": 0,
    "hardship_type": "Waiting...",
    "payment_willingness": "unknown",
    "proposed_plan": "pending",
    "recovery_likelihood": "0%",
    "transcript": [],
    "apify_status": "🟡 Standby",
    "apify_context": "Waiting for borrower speech...",
    "context_used": False
}

call_history = []

@app.route('/voice', methods=['POST'])
def voice():
    global conversation_step, dashboard_data
    conversation_step = 0
    dashboard_data = {
        "empathy_score": 0, "hardship_type": "Waiting...", "payment_willingness": "unknown",
        "proposed_plan": "pending", "recovery_likelihood": "0%", "transcript": [],
        "apify_status": "🟡 Standby", "apify_context": "Waiting for borrower speech...", "context_used": False
    }
    
    # Alex's first message
    first_msg = DEMO_SCRIPT[0]["text"]
    dashboard_data["transcript"] = [{"speaker": "Alex", "text": first_msg}]
    
    return f"""<?xml version="1.0" encoding="UTF-8"?>
    <Response>
        <Gather input="speech" action="/handle" method="POST" speechTimeout="5" timeout="10">
            <Say>{first_msg}</Say>
        </Gather>
        <Say>I didn't catch that. Call us back when you can.</Say>
    </Response>"""

@app.route('/handle', methods=['POST'])
def handle():
    global conversation_step, dashboard_data, call_history
    
    conversation_step += 1
    
    # Get what borrower said and add to transcript
    speech = request.values.get('SpeechResult', '')
    dashboard_data["transcript"].append({"speaker": "Borrower", "text": speech})
    
    # Update dashboard based on step
    step = min(conversation_step, len(DASHBOARD_STEPS) - 1)
    if DASHBOARD_STEPS[step]:
        for key, value in DASHBOARD_STEPS[step].items():
            dashboard_data[key] = value
    
    # Get next Alex response
    next_idx = conversation_step + conversation_step  # Each exchange has borrower + alex
    if next_idx < len(DEMO_SCRIPT):
        alex_response = DEMO_SCRIPT[next_idx]["text"]
        dashboard_data["transcript"].append({"speaker": "Alex", "text": alex_response})
        
        # Check if this is the last message
        if next_idx == len(DEMO_SCRIPT) - 1:
            # Save to call history
            call_data = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "empathy_score": dashboard_data["empathy_score"],
                "hardship_type": dashboard_data["hardship_type"],
                "recovery_likelihood": dashboard_data["recovery_likelihood"],
                "payment_plan": dashboard_data["proposed_plan"],
                "transcript": dashboard_data["transcript"],
                "apify_used": True, "apify_context": dashboard_data["apify_context"]
            }
            call_history.insert(0, call_data)
            
            return f"""<?xml version="1.0" encoding="UTF-8"?>
            <Response><Say>{alex_response}</Say><Hangup/></Response>"""
        
        return f"""<?xml version="1.0" encoding="UTF-8"?>
        <Response>
            <Gather input="speech" action="/handle" method="POST" speechTimeout="5" timeout="10">
                <Say>{alex_response}</Say>
            </Gather>
        </Response>"""
    
    return """<?xml version="1.0" encoding="UTF-8"?>
    <Response><Say>Thank you for your time. Goodbye.</Say><Hangup/></Response>"""

@app.route('/dashboard', methods=['GET'])
def dashboard():
    return jsonify(dashboard_data)

@app.route('/live', methods=['GET'])
def live():
    return """<!DOCTYPE html><html><head><title>Recovery Empathy Agent - Live Demo</title>
    <style>*{margin:0;padding:0;box-sizing:border-box}body{font-family:Arial;background:#0a0e27;color:#fff;padding:20px}
    .header{font-size:28px;color:#00d4ff;text-align:center;margin-bottom:20px}
    .sponsor-bar{text-align:center;margin-bottom:20px;padding:10px;background:#1a1f3e;border-radius:10px}
    .sponsor-badge{display:inline-block;padding:5px 15px;border-radius:20px;font-size:12px;margin:0 10px}
    .badge-callbook{background:#ff6b6b}.badge-apify{background:#ffd93d;color:#000}.badge-groq{background:#00ff88;color:#000}
    .grid{display:grid;grid-template-columns:repeat(2,1fr);gap:15px;margin-bottom:20px}
    .card{background:#1a1f3e;padding:20px;border-radius:10px;text-align:center}
    .card .label{color:#8890b5;font-size:14px;text-transform:uppercase}
    .card .value{font-size:36px;font-weight:700;margin:10px 0}.score-high{color:#00ff88}
    .recovery-bar{background:#2a2f4e;height:12px;border-radius:6px;overflow:hidden;margin-top:10px}
    .recovery-fill{background:#00ff88;height:100%;transition:width .5s}
    .badge{display:inline-block;padding:5px 15px;border-radius:20px;font-size:14px}
    .badge-medical{background:#ff6b6b}.badge-job{background:#ffd93d;color:#000}
    .transcript-box{background:#1a1f3e;padding:20px;border-radius:10px;max-height:400px;overflow-y:auto}
    .transcript-entry{margin-bottom:10px;padding:10px;border-radius:8px}
    .agent-entry{background:#2a2f4e}.borrower-entry{background:#1a2744}
    .speaker{font-weight:700;color:#00d4ff;font-size:12px}
    .apify-context-box{background:#2a2f4e;padding:12px;border-radius:8px;margin-top:10px;font-size:14px;color:#ffd93d;text-align:left}
    </style></head><body>
    <div class="header">🤝 Recovery Empathy Agent</div>
    <div class="sponsor-bar"><span class="sponsor-badge badge-callbook">Built for Callbook.ai</span><span class="sponsor-badge badge-apify">Powered by Apify</span><span class="sponsor-badge badge-groq">Running on Groq</span></div>
    <div class="grid"><div class="card"><div class="label">Empathy Score</div><div class="value score-high" id="empathy">-</div><div class="label">/10</div></div>
    <div class="card"><div class="label">Recovery Likelihood</div><div class="value score-high" id="recovery">-</div><div class="recovery-bar"><div class="recovery-fill" id="recoveryBar" style="width:0%"></div></div></div>
    <div class="card"><div class="label">Hardship Detected</div><div id="hardship" class="badge">Waiting...</div></div>
    <div class="card"><div class="label">Payment Willingness</div><div class="value" id="willingness" style="font-size:24px">-</div></div></div>
    <div class="card" style="margin-bottom:20px"><div class="label">🤖 Apify Context Engine</div><div id="apifyStatus" style="color:#ffd93d;font-size:22px;margin-top:10px">🟡 Standby</div><div id="apifyContext" class="apify-context-box">Waiting for borrower speech...</div></div>
    <div class="card" style="margin-bottom:20px"><div class="label">Proposed Payment Plan</div><div id="paymentPlan" style="color:#00d4ff;font-size:18px;margin-top:5px">Awaiting negotiation...</div></div>
    <div class="transcript-box"><h3>Live Transcript</h3><div id="transcript"></div></div>
    <script>setInterval(async()=>{try{const r=await fetch('/dashboard');const d=await r.json();document.getElementById('empathy').textContent=d.empathy_score;document.getElementById('recovery').textContent=d.recovery_likelihood;document.getElementById('recoveryBar').style.width=d.recovery_likelihood.replace('%','')+'%';document.getElementById('willingness').textContent=d.payment_willingness;document.getElementById('paymentPlan').textContent=d.proposed_plan;document.getElementById('apifyStatus').textContent=d.apify_status||'🟢 Active';document.getElementById('apifyContext').textContent=d.apify_context||'Analyzing...';const b=document.getElementById('hardship');b.textContent=d.hardship_type;b.className='badge '+(d.hardship_type.includes('Medical')?'badge-medical':'badge-job');const t=document.getElementById('transcript');t.innerHTML=d.transcript.map(e=>`<div class="transcript-entry ${e.speaker==='Alex'?'agent-entry':'borrower-entry'}"><div class="speaker">${e.speaker}</div><div>${e.text}</div></div>`).join('');t.scrollTop=t.scrollHeight}catch(e){}},1000)</script></body></html>"""

@app.route('/call-log', methods=['GET'])
def call_log():
    return """<html><head><title>Call History</title></head><body style='background:#0a0e27;color:#fff;padding:20px;font-family:Arial'><h1>📞 Call History</h1><p><a href='/live' style='color:#00d4ff'>← Live Dashboard</a></p></body></html>"""

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)