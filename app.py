from flask import Flask, render_template, request, session
import pdfplumber
import random
import time


app = Flask(__name__)
app.secret_key = "hackathon_secret_key"
QUESTION_BANK = {
    "Python": [
        {"q": "Which keyword creates a generator?", "options": ["return", "yield", "pass", "lambda"], "ans": "yield"},
        {"q": "Which data type is immutable?", "options": ["list", "set", "dict", "tuple"], "ans": "tuple"},
        {"q": "What does GIL stand for?", "options": ["Global Interpreter Lock", "General Index Loop", "Global Integer List", "None"], "ans": "Global Interpreter Lock"},
        {"q": "Which function converts iterator to list?", "options": ["list()", "iter()", "map()", "tuple()"], "ans": "list()"},
        {"q": "Which symbol is used for unpacking?", "options": ["&", "*", "#", "@"], "ans": "*"}
    ],

    "Java": [
        {"q": "Which keyword prevents inheritance?", "options": ["static", "final", "private", "protected"], "ans": "final"},
        {"q": "JVM converts bytecode to?", "options": ["Assembly", "Binary", "Machine code", "Source code"], "ans": "Machine code"},
        {"q": "Which collection does not allow duplicates?", "options": ["List", "Map", "Set", "Queue"], "ans": "Set"},
        {"q": "Which thread method pauses execution?", "options": ["wait()", "stop()", "sleep()", "halt()"], "ans": "sleep()"},
        {"q": "Which keyword is used to inherit a class?", "options": ["extends", "implements", "inherits", "instanceof"], "ans": "extends"}
    ],

    "SQL": [
        {"q": "Which command removes duplicate rows?", "options": ["DELETE", "UNIQUE", "DISTINCT", "TRUNCATE"], "ans": "DISTINCT"},
        {"q": "Which join returns all rows from left table?", "options": ["INNER", "RIGHT", "LEFT", "FULL"], "ans": "LEFT"},
        {"q": "Which constraint ensures uniqueness?", "options": ["NOT NULL", "PRIMARY KEY", "CHECK", "DEFAULT"], "ans": "PRIMARY KEY"},
        {"q": "ACID property ensures?", "options": ["Speed", "Reliability", "Security", "Scalability"], "ans": "Reliability"},
        {"q": "Which index improves search speed?", "options": ["Dense", "Sparse", "Primary", "All"], "ans": "All"}
    ],

    "HTML": [
        {"q": "Which tag improves SEO?", "options": ["div", "span", "section", "font"], "ans": "section"},
        {"q": "Which tag embeds video?", "options": ["media", "video", "embed", "object"], "ans": "video"},
        {"q": "Which attribute improves accessibility?", "options": ["class", "id", "alt", "style"], "ans": "alt"},
        {"q": "Which tag defines navigation?", "options": ["menu", "nav", "header", "aside"], "ans": "nav"},
        {"q": "HTML5 introduced?", "options": ["tables", "semantic tags", "frames", "fonts"], "ans": "semantic tags"}
    ],

    "CSS": [
        {"q": "Which layout is 1-dimensional?", "options": ["Grid", "Flexbox", "Float", "Table"], "ans": "Flexbox"},
        {"q": "Which unit is relative?", "options": ["px", "cm", "em", "pt"], "ans": "em"},
        {"q": "Which property controls stacking?", "options": ["position", "display", "z-index", "overflow"], "ans": "z-index"},
        {"q": "Which makes site responsive?", "options": ["float", "media queries", "inline", "visibility"], "ans": "media queries"},
        {"q": "Which selector has highest priority?", "options": ["class", "id", "tag", "group"], "ans": "id"}
    ],

    "JavaScript": [
        {"q": "Which keyword creates block scope?", "options": ["var", "let", "const", "both let & const"], "ans": "both let & const"},
        {"q": "What is closure?", "options": ["Function inside function", "Loop", "Object", "Event"], "ans": "Function inside function"},
        {"q": "Which handles async operations?", "options": ["callback", "promise", "async/await", "All"], "ans": "All"},
        {"q": "Hoisting applies to?", "options": ["variables", "functions", "both", "none"], "ans": "both"},
        {"q": "Which compares value & type?", "options": ["==", "=", "===", "!="], "ans": "==="}
    ],

    "DSA": [
        {"q": "Best case of binary search?", "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"], "ans": "O(1)"},
        {"q": "Stack follows?", "options": ["FIFO", "LIFO", "LILO", "FILO"], "ans": "LIFO"},
        {"q": "Hashing uses?", "options": ["array", "key-value", "tree", "graph"], "ans": "key-value"},
        {"q": "Recursion uses?", "options": ["heap", "queue", "stack", "tree"], "ans": "stack"},
        {"q": "Which is non-linear?", "options": ["array", "linked list", "tree", "queue"], "ans": "tree"}
    ],

    "React": [
        {"q": "Virtual DOM improves?", "options": ["speed", "memory", "security", "SEO"], "ans": "speed"},
        {"q": "Hooks introduced in?", "options": ["v15", "v16.8", "v17", "v18"], "ans": "v16.8"},
        {"q": "State is?", "options": ["mutable", "immutable", "static", "global"], "ans": "mutable"},
        {"q": "JSX stands for?", "options": ["JS XML", "Java Syntax", "JSON XML", "None"], "ans": "JS XML"},
        {"q": "useEffect replaces?", "options": ["constructor", "render", "lifecycle methods", "props"], "ans": "lifecycle methods"}
    ],

    "NodeJS": [
        {"q": "NodeJS is?", "options": ["single-threaded", "multi-threaded", "blocking", "synchronous"], "ans": "single-threaded"},
        {"q": "Event loop handles?", "options": ["CPU", "I/O", "memory", "disk"], "ans": "I/O"},
        {"q": "Which framework is Node-based?", "options": ["Django", "Flask", "Express", "Spring"], "ans": "Express"},
        {"q": "Middleware runs?", "options": ["before request", "after response", "both", "none"], "ans": "before request"},
        {"q": "REST uses?", "options": ["SOAP", "HTTP", "FTP", "SMTP"], "ans": "HTTP"}
    ],

    "Git": [
        {"q": "git fetch does?", "options": ["merge", "download", "push", "delete"], "ans": "download"},
        {"q": "HEAD refers to?", "options": ["branch", "commit", "repo", "remote"], "ans": "commit"},
        {"q": "Rebase does?", "options": ["merge history", "rewrite history", "delete branch", "clone"], "ans": "rewrite history"},
        {"q": "Fork is?", "options": ["local copy", "remote copy", "branch", "commit"], "ans": "remote copy"},
        {"q": "Conflict occurs when?", "options": ["same file edited", "push", "clone", "fetch"], "ans": "same file edited"}
    ],

    "Linux": [
        {"q": "chmod controls?", "options": ["process", "permission", "memory", "disk"], "ans": "permission"},
        {"q": "Kernel is?", "options": ["shell", "core", "UI", "driver"], "ans": "core"},
        {"q": "Cron is used for?", "options": ["backup", "schedule", "security", "monitoring"], "ans": "schedule"},
        {"q": "Which command lists files?", "options": ["ls", "pwd", "cat", "cd"], "ans": "ls"},
        {"q": "Process ID is?", "options": ["PID", "UID", "GID", "SID"], "ans": "PID"}
    ],

    "Networking": [
        {"q": "OSI has how many layers?", "options": ["5", "6", "7", "8"], "ans": "7"},
        {"q": "HTTPS uses?", "options": ["SSL/TLS", "FTP", "SSH", "SMTP"], "ans": "SSL/TLS"},
        {"q": "DNS translates?", "options": ["IP to name", "name to IP", "MAC", "port"], "ans": "name to IP"},
        {"q": "TCP is?", "options": ["connection-oriented", "connectionless", "stateless", "fast"], "ans": "connection-oriented"},
        {"q": "Firewall is used for?", "options": ["routing", "security", "switching", "storage"], "ans": "security"}
    ],

    "Cloud": [
        {"q": "EC2 belongs to?", "options": ["IaaS", "PaaS", "SaaS", "FaaS"], "ans": "IaaS"},
        {"q": "Container tool?", "options": ["VMware", "Docker", "AWS", "Linux"], "ans": "Docker"},
        {"q": "Load balancing improves?", "options": ["latency", "availability", "cost", "security"], "ans": "availability"},
        {"q": "Cloud is?", "options": ["on-demand", "offline", "manual", "local"], "ans": "on-demand"},
        {"q": "Auto-scaling adjusts?", "options": ["cost", "resources", "security", "network"], "ans": "resources"}
    ],

    "CyberSecurity": [
        {"q": "Phishing is?", "options": ["attack", "encryption", "defense", "firewall"], "ans": "attack"},
        {"q": "Hashing is?", "options": ["reversible", "irreversible", "symmetric", "asymmetric"], "ans": "irreversible"},
        {"q": "SQL injection targets?", "options": ["frontend", "database", "server", "network"], "ans": "database"},
        {"q": "Encryption ensures?", "options": ["confidentiality", "speed", "scalability", "availability"], "ans": "confidentiality"},
        {"q": "Firewall blocks?", "options": ["traffic", "malware", "unauthorized access", "data"], "ans": "unauthorized access"}
    ],

    "AI": [
        {"q": "Overfitting means?", "options": ["under learning", "perfect learning", "memorization", "random"], "ans": "memorization"},
        {"q": "Supervised learning uses?", "options": ["labels", "no labels", "rules", "heuristics"], "ans": "labels"},
        {"q": "NLP deals with?", "options": ["images", "speech", "text", "numbers"], "ans": "text"},
        {"q": "Neural network inspired by?", "options": ["brain", "heart", "computer", "math"], "ans": "brain"},
        {"q": "ML is subset of?", "options": ["AI", "DL", "DS", "IoT"], "ans": "AI"}
    ]
}





@app.route("/")
def index():
    return render_template("index.html")
    selected_questions = {}

    for skill in detected_skills:
        selected_questions[skill] = random.sample(
        QUESTION_BANK[skill], 2
    )

@app.route("/upload", methods=["POST"])
def upload():
    file = request.files["resume"]
    text = ""
    session["start_time"] = time.time()

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text()

    detected_skills = [
        skill for skill in QUESTION_BANK
        if skill.lower() in text.lower()
    ]

   
    selected_questions = {}

    for skill in detected_skills:
        selected_questions[skill] = random.sample(
            QUESTION_BANK[skill], 2
        )

    session["selected_questions"] = selected_questions
    session["start_time"] = time.time()

    return render_template("test.html", questions=selected_questions)

@app.route("/result", methods=["POST"])
def result():
    selected_questions = session.get("selected_questions", {})
    start_time = session.get("start_time")
    start_time = session.get("start_time")

    if start_time and time.time() - start_time > 300:
        return "Time exceeded"

    if time.time() - start_time > 300:
        return "Time exceeded"

    score = 0
    total = 0

    for key, user_ans in request.form.items():
        skill, idx = key.split("_")
        idx = int(idx)
        total += 1

        correct = selected_questions[skill][idx]["ans"]
        if user_ans == correct:
            score += 1

    truth_score = int((score / total) * 100)
    return render_template("result.html", score=truth_score)


if __name__ == "__main__":
    app.run(debug=True)
