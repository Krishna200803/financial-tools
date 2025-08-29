import io
import base64
from flask import Flask, render_template, request
import matplotlib
# This backend switch is important to prevent Matplotlib from trying to open a GUI window on the server
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

app = Flask(__name__)

# It's good practice to have a single route that handles both GET (showing the form)
# and POST (showing the results). This simplifies the logic.


@app.route('/')
def index():
    return render_template("index.html")


@app.route('/sip', methods=['GET', 'POST'])
def sip_calculator():
    # Initialize variables to None for the initial GET request
    result = None
    chart_url = None
    total_invested = None
    interest_earned = None
    
    # This block only runs when the user submits the form
    if request.method == 'POST':
        # --- 1. Get User Input ---
        monthly = float(request.form['monthly'])
        annual_rate = float(request.form['rate'])
        years = int(request.form['years'])
        
        # --- 2. Perform SIP Calculation ---
        monthly_rate = annual_rate / 100 / 12
        num_months = years * 12

        # Using the standard "annuity due" formula for investments at the beginning of the month
        if monthly_rate == 0:
            maturity_amount = monthly * num_months
            total_invested = monthly * num_months
            interest_earned = 0
        else:
            maturity_amount = monthly * (((1 + monthly_rate)**num_months - 1) / monthly_rate) * (1 + monthly_rate)
            total_invested = monthly * num_months
            interest_earned = maturity_amount - total_invested
        result = f"{maturity_amount:,.2f}" # Format with commas and 2 decimal places

        # --- 3. Calculate Values for the Pie Chart ---
        total_invested = monthly * num_months
        interest_earned = maturity_amount - total_invested

        # --- 4. Generate the Pie Chart Dynamically ---
        # Check if there's anything to chart to avoid errors
        if total_invested > 0 or interest_earned > 0:
            labels = 'Invested Amount', 'Interest Earned'
            sizes = [total_invested, interest_earned]
            colors = ["#ff6161", '#20c997'] # A nice blue and green
            explode = (0.05, 0) # Slightly separate the 'Invested Amount' slice

            # Create the figure and axes for the plot
            fig, ax = plt.subplots()
            ax.pie(sizes, explode=explode, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90,textprops={'fontsize': 10, 'color': 'red', 'weight': 'bold'} )
            ax.axis('equal')  # Ensures the pie chart is a perfect circle
            plt.title('Investment Breakdown',color='white', fontsize=30, weight='bold')

            # --- 5. Save Chart to a Memory Buffer (Instead of a file) ---
            buf = io.BytesIO()
            plt.savefig(buf, format='png', transparent=True)
            plt.close(fig) # Close the figure to free up memory
            buf.seek(0)
            
            # --- 6. Encode Image to Base64 and create a Data URI ---
            # This is the key change! We embed the image directly in the HTML.
            chart_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')
            chart_url = f'data:image/png;base64,{chart_base64}'

    # --- 7. Render the Template ---
    # This will render the form on a GET request, and the form with results on a POST request.
    # Make sure your HTML file is named 'sip.html' and is in a 'templates' folder.
    return render_template('sip.html', result=result, chart_url=chart_url,total_invested=total_invested,
    interest_earned=interest_earned)

# You can add your EMI calculator logic here as a separate route if you wish

@app.route('/emi', methods=['GET', 'POST'])
def emi():
    emi_value = None
    chart_url = None

    if request.method == 'POST':
        principal = float(request.form['principal'])
        annual_rate = float(request.form['rate']) / 100
        years = int(request.form['years'])
        months = years * 12
        monthly_rate = annual_rate / 12

        # EMI Formula
        if monthly_rate > 0:
            emi_value = principal * monthly_rate * ((1 + monthly_rate) ** months) / (((1 + monthly_rate) ** months) - 1)
            emi_value = round(emi_value, 2)
        else:
            emi_value = round(principal / months, 2)

        # Calculate totals
        total_payment = emi_value * months
        total_interest = total_payment - principal

        # Pie Chart
        labels = ['Principal', 'Interest']
        sizes = [principal, total_interest]
        colors = ['#3498db', "#3ce74a"]

        plt.figure(figsize=(5,5))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90,textprops={'fontsize': 10, 'color': 'red', 'weight': 'bold'})
        plt.title("EMI Payment Breakdown",color='white', fontsize=20,weight='bold')

        # Save to base64
        buf = io.BytesIO()
        plt.savefig(buf, format='png', transparent=True)
        buf.seek(0)
        chart_url = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode('utf-8')
        buf.close()
        plt.close()

    return render_template("emi.html", emi=emi_value, chart_url=chart_url)
if __name__ == '__main__':
    # Set debug=True for development, which provides helpful error messages
    app.run(debug=False)
