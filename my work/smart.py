# ╔══════════════════════════════════════════════════╗
# ║         SmartPlan AI — Python Backend            ║
# ║  Run: pip install flask flask-cors               ║
# ║  Then: python app.py                             ║
# ║  Open: http://localhost:5000                     ║
# ╚══════════════════════════════════════════════════╝

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime, date, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from anthropic import Anthropic
from dotenv import load_dotenv
import json, os, random, re, logging

# Load environment variables
load_dotenv()

# Configuration
app = Flask(__name__, static_folder='.')
CORS(app, resources={r"/api/*": {"origins": ["http://localhost:*", "http://127.0.0.1:*"]}})
app.logger.setLevel(logging.INFO)

# Use environment variable for API key (not hardcoded!)
ANTHROPIC_KEY = os.getenv('ANTHROPIC_KEY', '')
client = Anthropic(api_key=ANTHROPIC_KEY)

# ╔═══════════════════════════════════════════════════════╗
# ║          FIREBASE CONFIGURATION (Ek Hi Jagah!)        ║
# ║    Sabke liye same config - kisi aur ko setup nahi   ║
# ╚═══════════════════════════════════════════════════════╝
FIREBASE_CONFIG = {
    "apiKey": os.getenv('FIREBASE_API_KEY', "AIzaSyDD_z8w_YOUR_API_KEY_HERE"),
    "authDomain": os.getenv('FIREBASE_AUTH_DOMAIN', "smartplan-project.firebaseapp.com"),
    "projectId": os.getenv('FIREBASE_PROJECT_ID', "smartplan-project"),
    "storageBucket": os.getenv('FIREBASE_STORAGE_BUCKET', "smartplan-project.appspot.com"),
    "messagingSenderId": os.getenv('FIREBASE_MESSAGING_SENDER_ID', "123456789012"),
    "appId": os.getenv('FIREBASE_APP_ID', "1:123456789012:web:abcdef1234567890"),
    "databaseURL": os.getenv('FIREBASE_DATABASE_URL', "https://smartplan-project.firebaseio.com")
}

DATA = 'data'
os.makedirs(DATA, exist_ok=True)


USERS_F  = os.path.join(DATA, 'users.json')
TASKS_F  = os.path.join(DATA, 'tasks.json')
GROUPS_F = os.path.join(DATA, 'groups.json')
NOTIFS_F = os.path.join(DATA, 'notifications.json')

QUOTES = [
    "The secret of getting ahead is getting started. — Mark Twain",
    "It always seems impossible until it's done. — Nelson Mandela",
    "Don't watch the clock; do what it does. Keep going.",
    "Believe you can and you're halfway there. — Roosevelt",
    "Push yourself, because no one else is going to do it for you.",
    "Great things never come from comfort zones.",
    "Dream it. Wish it. Do it.",
    "Little by little, a little becomes a lot.",
    "Start where you are. Use what you have. Do what you can.",
    "The harder you work, the greater you feel when you achieve it."
]

def load(f):
    if not os.path.exists(f): return {}
    try:
        with open(f, 'r', encoding='utf-8') as fp: return json.load(fp)
    except (json.JSONDecodeError, IOError) as e:
        app.logger.error(f"Error loading {f}: {e}")
        return {}

def save(f, data):
    try:
        with open(f, 'w', encoding='utf-8') as fp: json.dump(data, fp, indent=2, ensure_ascii=False)
    except IOError as e:
        app.logger.error(f"Error saving {f}: {e}")

def hash_pass(p): return generate_password_hash(p, method='pbkdf2:sha256')
def verify_pass(p, h): return check_password_hash(h, p)
def now_time(): return datetime.now().strftime('%I:%M %p')
def today(): return date.today().isoformat()
def is_valid_date(date_str):
    try:
        datetime.strptime(date_str, '%Y-%m-%d')
        return True
    except (ValueError, TypeError):
        return False

def add_notif(email, ntype, title, desc, icon):
    all_n = load(NOTIFS_F)
    if email not in all_n: all_n[email] = []
    all_n[email].insert(0, {
        'id': 'n'+str(int(datetime.now().timestamp()*1000)),
        'type': ntype, 'title': title, 'desc': desc,
        'icon': icon, 'time': now_time(),
        'ts': int(datetime.now().timestamp())
    })
    all_n[email] = all_n[email][:50]
    save(NOTIFS_F, all_n)

# ─── SERVE HTML ───────────────────────────────────
@app.route('/')
def home():
    return send_from_directory('.', 'SmartPlan_Final (1).html')

@app.route('/api/ai', methods=['POST'])
def ai_chat():
    try:
        d = request.get_json()
        if not d:
            return jsonify({'success': False, 'message': 'Invalid JSON!'}), 400
        
        user_message = d.get('message', '').strip()
        if not user_message:
            return jsonify({'success': False, 'message': 'Message bharo!'}), 400
        
        # Check if API key has credits
        if not ANTHROPIC_KEY or ANTHROPIC_KEY == '':
            # Demo response when no key
            demo_response = "🤖 Demo Mode: AI temporarily disabled. Please add Anthropic API credits to use this feature."
            return jsonify({
                'success': True,
                'content': [{'text': demo_response}]
            })
        
        try:
            # Call Anthropic API (with credits)
            message = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1024,
                messages=[
                    {
                        "role": "user",
                        "content": user_message
                    }
                ],
                system="You are a helpful AI assistant for a task planning app called SmartPlan. You help users with task management, productivity tips, and motivation. Answer in the same language as the user (English or Hindi). Keep responses concise and helpful."
            )
            
            ai_response = message.content[0].text
            
            return jsonify({
                'success': True,
                'content': [
                    {'text': ai_response}
                ]
            })
        except Exception as api_error:
            # If API fails (no credits), return demo response
            error_str = str(api_error)
            if 'credit' in error_str.lower() or 'balance' in error_str.lower():
                demo_response = "💳 AI: Your Anthropic account needs credits. Please add credits at console.anthropic.com to use AI features."
            else:
                demo_response = "🤖 AI Demo: Unable to reach API. Check your API key or credits."
            
            return jsonify({
                'success': True,
                'content': [{'text': demo_response}]
            })
    
    except Exception as e:
        app.logger.error(f"AI chat error: {e}")
        return jsonify({
            'success': False,
            'message': f'Error: {str(e)}'
        }), 500

# ─── FIREBASE CONFIG ENDPOINT ─────────────────────
@app.route('/api/firebase-config', methods=['GET'])
def get_firebase_config_endpoint():
    """
    Sabke liye EK HI Firebase config!
    Ye endpoint se sab ko same Firebase milta hai.
    Kisi aur ko alag setup nahi karna padta!
    """
    try:
        return jsonify({
            'success': True,
            'config': FIREBASE_CONFIG
        })
    except Exception as e:
        app.logger.error(f"Firebase config error: {e}")
        return jsonify({
            'success': False,
            'message': 'Firebase config nahi mila!'
        }), 500

# ─── AUTH ─────────────────────────────────────────
@app.route('/api/register', methods=['POST'])
def register():
    try:
        d = request.get_json()
        if not d:
            return jsonify({'success':False,'message':'Invalid JSON!'}),400
        name = d.get('name','').strip()
        email = d.get('email','').strip().lower()
        pwd = d.get('password','').strip()
        color = d.get('color','#4F6EF7')
        if not name or not email or not pwd:
            return jsonify({'success':False,'message':'Sab fields bharo!'}),400
        if len(pwd)<6:
            return jsonify({'success':False,'message':'Password min 6 characters!'}),400
        if '@' not in email:
            return jsonify({'success':False,'message':'Valid email daalo!'}),400
        users = load(USERS_F)
        if email in users:
            return jsonify({'success':False,'message':'Email pehle se hai!'}),409
        users[email] = {'name':name,'email':email,'password':hash_pass(pwd),'color':color,'quoteMode':'daily','joinDate':today()}
        save(USERS_F, users)
        all_t = load(TASKS_F); all_t[email] = {}; save(TASKS_F, all_t)
        return jsonify({'success':True,'message':f'Account bana! Welcome {name} 🎉','user':{'name':name,'email':email,'color':color}})
    except Exception as e:
        app.logger.error(f"Register error: {e}")
        return jsonify({'success':False,'message':'Server error!'}),500

@app.route('/api/login', methods=['POST'])
def login():
    try:
        d = request.get_json()
        if not d:
            return jsonify({'success':False,'message':'Invalid JSON!'}),400
        email = d.get('email','').strip().lower()
        pwd = d.get('password','').strip()
        users = load(USERS_F)
        if email not in users:
            return jsonify({'success':False,'message':'Email registered nahi!'}),401
        if not verify_pass(pwd, users[email]['password']):
            return jsonify({'success':False,'message':'Password galat!'}),401
        u = users[email].copy(); u.pop('password')
        return jsonify({'success':True,'message':f'Welcome back, {u["name"]}!','user':u})
    except Exception as e:
        app.logger.error(f"Login error: {e}")
        return jsonify({'success':False,'message':'Server error!'}),500

@app.route('/api/user/<email>', methods=['GET'])
def get_user(email):
    users = load(USERS_F); email = email.lower()
    if email not in users: return jsonify({'success':False}),404
    u = users[email].copy(); u.pop('password',None)
    return jsonify({'success':True,'user':u})

@app.route('/api/user/<email>', methods=['PUT'])
def update_user(email):
    try:
        d = request.get_json()
        if not d:
            return jsonify({'success':False,'message':'Invalid JSON!'}),400
        users = load(USERS_F); email = email.lower()
        if email not in users: return jsonify({'success':False}),404
        for k in ['name','color','quoteMode']:
            if k in d: users[email][k] = d[k]
        save(USERS_F, users)
        return jsonify({'success':True,'message':'Profile update ho gaya!'})
    except Exception as e:
        app.logger.error(f"Update user error: {e}")
        return jsonify({'success':False,'message':'Server error!'}),500

# ─── TASKS ────────────────────────────────────────
@app.route('/api/tasks/<email>', methods=['GET'])
def get_tasks(email):
    email = email.lower()
    all_t = load(TASKS_F)
    tasks = all_t.get(email, {})
    t_list = list(tasks.values())
    overdue = [t for t in t_list if not t.get('done') and t.get('date','') < today() and t.get('date','')]
    quote = random.choice(QUOTES) if overdue else None
    return jsonify({'success':True,'tasks':tasks,'overdueCount':len(overdue),'motivationalQuote':quote})

@app.route('/api/tasks/<email>', methods=['POST'])
def add_task(email):
    try:
        email = email.lower()
        d = request.get_json()
        if not d:
            return jsonify({'success':False,'message':'Invalid JSON!'}),400
        name = d.get('name','').strip()
        if not name: return jsonify({'success':False,'message':'Task naam daalo!'}),400
        task_date = d.get('date','')
        if task_date and not is_valid_date(task_date):
            return jsonify({'success':False,'message':'Valid date format: YYYY-MM-DD'}),400
        tid = 't'+str(int(datetime.now().timestamp()*1000))
        task = {'id':tid,'name':name,'date':task_date,'time':d.get('time',''),
                'cat':d.get('cat','personal'),'prio':d.get('prio','medium'),
                'done':False,'createdAt':today(),'completedAt':None}
        all_t = load(TASKS_F)
        if email not in all_t: all_t[email] = {}
        all_t[email][tid] = task
        save(TASKS_F, all_t)
        add_notif(email,'done','Task Added',f'"{name}" add hua','🆕')
        return jsonify({'success':True,'task':task,'message':'Task add ho gaya!'})
    except Exception as e:
        app.logger.error(f"Add task error: {e}")
        return jsonify({'success':False,'message':'Server error!'}),500

@app.route('/api/tasks/<email>/<tid>', methods=['PUT'])
def update_task(email, tid):
    try:
        email = email.lower()
        d = request.get_json()
        if not d:
            return jsonify({'success':False,'message':'Invalid JSON!'}),400
        all_t = load(TASKS_F)
        if email not in all_t or tid not in all_t[email]:
            return jsonify({'success':False,'message':'Task nahi mila!'}),404
        task = all_t[email][tid]
        if 'date' in d and d['date'] and not is_valid_date(d['date']):
            return jsonify({'success':False,'message':'Valid date format: YYYY-MM-DD'}),400
        for k in ['name','date','time','cat','prio','done']:
            if k in d: task[k] = d[k]
        if d.get('done') == True:
            task['completedAt'] = today()
            add_notif(email,'done','Task Done!',f'"{task["name"]}" complete! 🎉','✅')
        elif d.get('done') == False:
            task['completedAt'] = None
        save(TASKS_F, all_t)
        return jsonify({'success':True,'task':task})
    except Exception as e:
        app.logger.error(f"Update task error: {e}")
        return jsonify({'success':False,'message':'Server error!'}),500

@app.route('/api/tasks/<email>/<tid>', methods=['DELETE'])
def delete_task(email, tid):
    email = email.lower()
    all_t = load(TASKS_F)
    if email in all_t and tid in all_t[email]:
        del all_t[email][tid]; save(TASKS_F, all_t)
    return jsonify({'success':True,'message':'Task delete ho gaya!'})

# ─── SCHEDULE ─────────────────────────────────────
@app.route('/api/schedule/<email>', methods=['GET'])
def get_schedule(email):
    email = email.lower()
    date_p = request.args.get('date', today())
    all_t = load(TASKS_F)
    tasks = [t for t in all_t.get(email,{}).values() if t.get('date')==date_p]
    tasks.sort(key=lambda t: t.get('time','99:99'))
    return jsonify({'success':True,'tasks':tasks,'date':date_p})

# ─── GROUPS ───────────────────────────────────────
@app.route('/api/groups', methods=['GET'])
def get_groups():
    email = request.args.get('email','').lower()
    groups = load(GROUPS_F)
    if not isinstance(groups, list): groups = []
    if email: groups = [g for g in groups if email in g.get('members',[])]
    return jsonify({'success':True,'groups':groups})

@app.route('/api/groups', methods=['POST'])
def create_group():
    try:
        d = request.get_json()
        if not d:
            return jsonify({'success':False,'message':'Invalid JSON!'}),400
        name = d.get('name','').strip()
        creator = d.get('createdBy','').lower()
        if not name or not creator:
            return jsonify({'success':False,'message':'Naam aur creator chahiye!'}),400
        users = load(USERS_F)
        if creator not in users:
            return jsonify({'success':False,'message':'Creator user nahi hai!'}),404
        group = {'id':'g'+str(int(datetime.now().timestamp()*1000)),
                 'name':name,'members':[creator],'tasks':[],'createdBy':creator,
                 'createdAt':datetime.now().isoformat()}
        groups = load(GROUPS_F)
        if not isinstance(groups,list): groups=[]
        groups.append(group); save(GROUPS_F, groups)
        return jsonify({'success':True,'group':group,'message':f'Group "{name}" bana!'})
    except Exception as e:
        app.logger.error(f"Create group error: {e}")
        return jsonify({'success':False,'message':'Server error!'}),500

@app.route('/api/groups/<gid>/members', methods=['POST'])
def add_member(gid):
    try:
        d = request.get_json()
        if not d:
            return jsonify({'success':False,'message':'Invalid JSON!'}),400
        new_m = d.get('email','').strip().lower()
        if not new_m:
            return jsonify({'success':False,'message':'Email daalo!'}),400
        users = load(USERS_F)
        if new_m not in users:
            return jsonify({'success':False,'message':f'User "{new_m}" register nahi hai!'}),404
        groups = load(GROUPS_F)
        if not isinstance(groups, list): groups = []
        g = next((x for x in groups if x['id']==gid), None)
        if not g: return jsonify({'success':False,'message':'Group nahi mila!'}),404
        if new_m in g['members']: return jsonify({'success':False,'message':'Pehle se member!'}),409
        g['members'].append(new_m); save(GROUPS_F, groups)
        mname = users[new_m]['name']
        for m in g['members']: add_notif(m,'group','New Member!',f'{mname} joined "{g["name"]}"','👥')
        return jsonify({'success':True,'message':f'{new_m} add ho gaya!'})
    except Exception as e:
        app.logger.error(f"Add member error: {e}")
        return jsonify({'success':False,'message':'Server error!'}),500

@app.route('/api/groups/<gid>/tasks', methods=['POST'])
def add_group_task(gid):
    try:
        d = request.get_json()
        if not d:
            return jsonify({'success':False,'message':'Invalid JSON!'}),400
        name = d.get('name','').strip()
        by = d.get('addedBy','').lower()
        if not name: return jsonify({'success':False,'message':'Task naam chahiye!'}),400
        groups = load(GROUPS_F); users = load(USERS_F)
        if not isinstance(groups, list): groups = []
        g = next((x for x in groups if x['id']==gid), None)
        if not g: return jsonify({'success':False,'message':'Group nahi mila!'}),404
        task = {'id':'gt'+str(int(datetime.now().timestamp()*1000)),
                'name':name,'by':users.get(by,{}).get('name',by),
                'byEmail':by,'done':False,'addedAt':datetime.now().isoformat()}
        if 'tasks' not in g: g['tasks']=[]
        g['tasks'].append(task); save(GROUPS_F, groups)
        bname = users.get(by,{}).get('name',by)
        for m in g['members']:
            add_notif(m,'group','Group Task!',f'"{name}" added by {bname}','📋')
        return jsonify({'success':True,'task':task,'message':'Group task add!'})
    except Exception as e:
        app.logger.error(f"Add group task error: {e}")
        return jsonify({'success':False,'message':'Server error!'}),500

@app.route('/api/groups/<gid>', methods=['DELETE'])
def delete_group(gid):
    groups = load(GROUPS_F)
    groups = [g for g in groups if g['id']!=gid]
    save(GROUPS_F, groups)
    return jsonify({'success':True,'message':'Group delete ho gaya!'})

# ─── NOTIFICATIONS ────────────────────────────────
@app.route('/api/notifications/<email>', methods=['GET'])
def get_notifs(email):
    all_n = load(NOTIFS_F)
    return jsonify({'success':True,'notifications':all_n.get(email.lower(),[])})

@app.route('/api/notifications/<email>', methods=['DELETE'])
def clear_notifs(email):
    all_n = load(NOTIFS_F); all_n[email.lower()]=[]
    save(NOTIFS_F, all_n)
    return jsonify({'success':True,'message':'Clear ho gayi!'})

# ─── STATS ────────────────────────────────────────
@app.route('/api/stats/<email>', methods=['GET'])
def get_stats(email):
    email = email.lower()
    all_t = load(TASKS_F)
    tasks = list(all_t.get(email,{}).values())
    td = today()
    total = len(tasks)
    done = len([t for t in tasks if t.get('done')])
    overdue = len([t for t in tasks if not t.get('done') and t.get('date','') < td and t.get('date','')])
    rate = round((done/total)*100) if total>0 else 0
    cats = {}
    for t in tasks:
        c = t.get('cat','personal')
        if c not in cats: cats[c]={'total':0,'done':0}
        cats[c]['total']+=1
        if t.get('done'): cats[c]['done']+=1
    daily = {}
    for i in range(7):
        d = (date.today()-timedelta(days=i)).isoformat()
        daily[d] = {
            'added':len([t for t in tasks if (t.get('createdAt') or t.get('date',''))==d]),
            'completed':len([t for t in tasks if t.get('completedAt')==d])
        }
    return jsonify({'success':True,'stats':{'total':total,'done':done,'overdue':overdue,'rate':rate,'categories':cats,'daily':daily}})

# ─── QUOTE ────────────────────────────────────────
@app.route('/api/quote', methods=['GET'])
def get_quote():
    return jsonify({'success':True,'quote':random.choice(QUOTES)})

# ─── START ────────────────────────────────────────
if __name__ == '__main__':
    print("=" * 55)
    print("  🚀 SmartPlan Backend Starting...")
    print("  🌐 Open: http://localhost:5000")
    print("  📂 Data saved in: ./data/ folder")
    print("=" * 55)
    app.run(debug=True, port=5000, host='0.0.0.0')

