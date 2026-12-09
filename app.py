from flask import Flask, request, render_template
from sender import FBSender
import time

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    results = []
    warning = None
    
    if request.method == 'POST':
        raw_numbers = request.form.get('numbers', '').strip()
        raw_proxies = request.form.get('proxies', '').strip()

        if raw_numbers:
            numbers = [line.strip() for line in raw_numbers.splitlines() if line.strip()]
            proxies = [line.strip() for line in raw_proxies.splitlines() if line.strip()]
            
            # Render 100s timeout limit safeguard
            if len(numbers) > 25:
                warning = f"You entered {len(numbers)} numbers. To prevent Render timeout, only the first 25 are being processed."
                numbers = numbers[:25]
            
            for i, number in enumerate(numbers):
                proxy = None
                if proxies:
                    proxy = proxies[i % len(proxies)]

                sender = FBSender(proxy)
                res = sender.request_reset(number)
                
                results.append({
                    "number": number,
                    "proxy_used": proxy if proxy else "Direct IP",
                    "ok": res["ok"],
                    "msg": res["msg"]
                })
                
                # Delay to avoid FB burst detection
                time.sleep(1.5) 

    return render_template('index.html', results=results, warning=warning)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
