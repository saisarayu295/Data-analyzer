from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
from .forms import UserRegistrationForm
from .models import UserRegistrationModel
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import io
import base64
import os
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder
import json
import google.generativeai as genai
from django.conf import settings

# Your Gemini API Key
genai.configure(api_key="AIzaSyAysVqWZ-Ydq8NTcPZN6QwpVX5JkEDE17Q")

# Base Page
def base(request):
    return render(request, 'base.html')

# Registration
def UserRegisterActions(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful.')
            return render(request, 'UserRegistration.html')
        else:
            messages.error(request, ' Email or Mobile already exists.')
    else:
        form = UserRegistrationForm()
    return render(request, 'UserRegistration.html', {'form': form})

# Login
def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('password')
        try:
            user = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            if user.status == "activated":
                request.session['id'] = user.id
                request.session['loggeduser'] = user.name
                return redirect('UserHome')
            else:
                messages.error(request, 'Your account is not activated.')
        except UserRegistrationModel.DoesNotExist:
            messages.error(request, 'Invalid Login ID or Password')
    return render(request, 'UserLogin.html')

# Dashboard
def UserHome(request):
    return render(request, 'users/UserHome.html')

#  AI-Powered Dataset Analysis
def analyse_dataset(request):
    context = {}
    if request.method == 'POST' and request.FILES.get('dataset'):
        uploaded_file = request.FILES['dataset']
        fs = FileSystemStorage()
        filename = fs.save('last_uploaded.csv', uploaded_file)
        filepath = fs.path(filename)

        try:
            # File type checks
            ext = os.path.splitext(filename)[1].lower()
            if ext == '.csv':
                df = pd.read_csv(filepath, encoding='utf-8', engine='python')
            elif ext == '.tsv':
                df = pd.read_csv(filepath, sep='\t', encoding='utf-8')
            elif ext == '.xlsx':
                df = pd.read_excel(filepath, engine='openpyxl')
            elif ext == '.xls':
                df = pd.read_excel(filepath, engine='xlrd')
            else:
                raise ValueError('Unsupported file format. Please upload a CSV, Excel, or TSV file.')

            context['columns'] = df.columns.tolist()
            context['shape'] = df.shape
            context['describe_html'] = df.describe(include='all').fillna('').to_html(classes='table table-bordered')

            # Save most frequent categorical column name to session
            cat_cols = df.select_dtypes(include='object').columns
            most_common_col = None
            for col in cat_cols:
                if df[col].nunique() > 1 and df[col].nunique() < len(df) * 0.9:
                    most_common_col = col
                    break
            request.session['dashboard_col'] = most_common_col

            # Correlation Heatmap
            fig, ax = plt.subplots(figsize=(6, 5))
            sns.heatmap(df.corr(numeric_only=True), annot=True, fmt=".2f", cmap='coolwarm', ax=ax)
            image_stream = io.BytesIO()
            plt.tight_layout()
            fig.savefig(image_stream, format='png')
            image_stream.seek(0)
            heatmap_base64 = base64.b64encode(image_stream.read()).decode('utf-8')
            context['heatmap'] = heatmap_base64

            # Gemini AI Insight
            sample_data = df.head(10).to_csv(index=False)
            prompt = f"""
You are an expert AI data analyst. Analyze this dataset sample and provide:
1. Key insights and patterns
2. Data cleaning or preprocessing needed
3. Recommended ML algorithms and why

Dataset Sample:
{sample_data}
"""
            model = genai.GenerativeModel("models/gemini-2.0-flash")
            response = model.generate_content(prompt, generation_config=genai.types.GenerationConfig(
                temperature=0.5, top_p=1, max_output_tokens=512))
            context['ai_insight'] = response.text if hasattr(response, 'text') else str(response)

        except Exception as e:
            messages.error(request, f" Error analyzing dataset: {e}")

    return render(request, 'users/analyse.html', context)

#  Dashboard View
def dashboard_view(request):
    df_path = os.path.join(settings.MEDIA_ROOT, 'last_uploaded.csv')
    if not os.path.exists(df_path):
        messages.error(request, "No dataset available. Please analyze one first.")
        return redirect('generate_docs')

    df = pd.read_csv(df_path)
    charts = []

    # Get all categorical columns
    cat_cols = df.select_dtypes(include='object').columns.tolist()
    num_cols = df.select_dtypes(include='number').columns.tolist()

    # Limit to 5 charts for performance
    selected_cols = (cat_cols + num_cols)[:5]

    for col in selected_cols:
        if col in df.columns and df[col].nunique() > 1:
            chart_data = df[col].value_counts().reset_index()
            chart_data.columns = ['label', 'value']
            fig = px.pie(chart_data, names='label', values='value',
                         title=f'{col} Distribution', hole=0.3)
            fig.update_traces(textinfo='percent+label')
            charts.append(json.dumps(fig, cls=PlotlyJSONEncoder))

    return render(request, 'users/dashboard.html', {
        'charts': charts,
        'back_url': 'generate_docs'
    })




