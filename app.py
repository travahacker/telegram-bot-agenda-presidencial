import gradio as gr
import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import gender_guesser.detector as gender
import plotly.express as px
import plotly.graph_objects as go
from collections import defaultdict
import re

def scrape_conference_program():
    """
    Extrai todas as sess?es da programa??o do evento Cooperative AI
    """
    url = "https://platform.coop/events/cooperativeai/program/"
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        
        sessions = []
        session_items = soup.find_all('li', class_='session')
        
        for i, session in enumerate(session_items):
            # Extrair hor?rio
            time_elem = session.find('time', class_='session__time')
            if not time_elem:
                continue
            
            time_str = time_elem.get('datetime', '')
            title_elem = session.find('p', class_='session__title')
            title = title_elem.get_text(strip=True) if title_elem else "Sem t?tulo"
            
            # Extrair participantes
            participants_elem = session.find('p', class_='session__participants')
            participants = []
            if participants_elem:
                participants_text = participants_elem.get_text(strip=True)
                # Separar por v?rgula
                participants = [p.strip() for p in participants_text.split(',') if p.strip()]
            
            # Calcular dura??o (pr?xima sess?o - sess?o atual)
            if time_str:
                sessions.append({
                    'time': time_str,
                    'title': title,
                    'participants': participants,
                    'num_participants': len(participants)
                })
        
        # Calcular dura??es
        for i in range(len(sessions)):
            current_time = datetime.fromisoformat(sessions[i]['time'])
            
            if i < len(sessions) - 1:
                next_time = datetime.fromisoformat(sessions[i+1]['time'])
                duration = (next_time - current_time).total_seconds() / 60  # em minutos
            else:
                # ?ltima sess?o - assumir 1 hora
                duration = 60
            
            sessions[i]['duration_minutes'] = duration
            sessions[i]['time_formatted'] = current_time.strftime('%d/%m/%Y %H:%M')
        
        return sessions
    
    except Exception as e:
        return {"error": str(e)}


def analyze_gender(name):
    """
    Analisa o g?nero prov?vel baseado no primeiro nome usando gender_guesser
    """
    d = gender.Detector()
    
    # Limpar o nome (remover t?tulos, etc)
    name = name.strip()
    first_name = name.split()[0] if name else ""
    
    # Remover t?tulos comuns
    titles = ['Dr.', 'Prof.', 'Mr.', 'Mrs.', 'Ms.', 'Miss', 'Mx.']
    for title in titles:
        first_name = first_name.replace(title, '').strip()
    
    if not first_name:
        return 'unknown'
    
    # Detectar g?nero
    result = d.get_gender(first_name)
    
    # Mapear resultados
    # gender_guesser retorna: male, female, mostly_male, mostly_female, andy (andr?gino), unknown
    if result in ['male', 'mostly_male']:
        return 'masculino'
    elif result in ['female', 'mostly_female']:
        return 'feminino'
    elif result == 'andy':
        return 'andr?gino/neutro'
    else:
        return 'desconhecido'


def analyze_conference_bias():
    """
    Analisa poss?vel vi?s de g?nero na distribui??o de tempo por palestrante
    """
    sessions = scrape_conference_program()
    
    if isinstance(sessions, dict) and 'error' in sessions:
        return f"Erro ao extrair dados: {sessions['error']}", None, None, None
    
    # Criar lista detalhada de participantes com tempo
    participants_data = []
    
    for session in sessions:
        if session['participants']:
            # Dividir tempo da sess?o igualmente entre participantes
            time_per_person = session['duration_minutes'] / len(session['participants'])
            
            for participant in session['participants']:
                gender_guess = analyze_gender(participant)
                participants_data.append({
                    'Nome': participant,
                    'Sess?o': session['title'],
                    'Hor?rio': session['time_formatted'],
                    'Dura??o da Sess?o (min)': session['duration_minutes'],
                    'Tempo Atribu?do (min)': time_per_person,
                    'G?nero Estimado': gender_guess
                })
    
    # Criar DataFrame
    df = pd.DataFrame(participants_data)
    
    # An?lise agregada por g?nero
    gender_summary = df.groupby('G?nero Estimado').agg({
        'Tempo Atribu?do (min)': ['sum', 'count', 'mean']
    }).round(2)
    
    gender_summary.columns = ['Tempo Total (min)', 'N?mero de Participa??es', 'Tempo M?dio por Participa??o (min)']
    gender_summary = gender_summary.reset_index()
    
    # Converter tempo para horas para melhor visualiza??o
    gender_summary['Tempo Total (horas)'] = (gender_summary['Tempo Total (min)'] / 60).round(2)
    
    # Gr?fico de pizza - Distribui??o de tempo por g?nero
    fig_pie = px.pie(
        gender_summary, 
        values='Tempo Total (min)', 
        names='G?nero Estimado',
        title='Distribui??o de Tempo Total por G?nero Estimado',
        color_discrete_map={
            'masculino': '#4A90E2',
            'feminino': '#E94B8B',
            'andr?gino/neutro': '#9B59B6',
            'desconhecido': '#95A5A6'
        }
    )
    
    # Gr?fico de barras - Compara??o
    fig_bars = go.Figure()
    
    fig_bars.add_trace(go.Bar(
        name='Tempo Total (horas)',
        x=gender_summary['G?nero Estimado'],
        y=gender_summary['Tempo Total (horas)'],
        marker_color=['#4A90E2', '#E94B8B', '#9B59B6', '#95A5A6'][:len(gender_summary)]
    ))
    
    fig_bars.update_layout(
        title='Tempo Total de Participa??o por G?nero',
        xaxis_title='G?nero Estimado',
        yaxis_title='Tempo Total (horas)',
        showlegend=False
    )
    
    # Estat?sticas descritivas
    total_time = gender_summary['Tempo Total (min)'].sum()
    gender_summary['Percentual do Tempo'] = ((gender_summary['Tempo Total (min)'] / total_time) * 100).round(2)
    
    # Texto de an?lise
    analysis_text = f"""
    ## ?? An?lise de Vi?s de G?nero - Cooperative AI Conference
    
    ### Resumo Geral:
    - **Total de participa??es analisadas:** {len(df)}
    - **Tempo total de programa??o:** {total_time/60:.2f} horas
    - **N?mero de sess?es:** {len(sessions)}
    
    ### Distribui??o por G?nero:
    """
    
    for _, row in gender_summary.iterrows():
        analysis_text += f"""
    **{row['G?nero Estimado'].upper()}:**
    - Tempo total: {row['Tempo Total (horas)']} horas ({row['Percentual do Tempo']:.1f}% do total)
    - N?mero de participa??es: {int(row['N?mero de Participa??es'])}
    - Tempo m?dio por participa??o: {row['Tempo M?dio por Participa??o (min)']:.1f} minutos
    """
    
    # Calcular diferen?a percentual entre masculino e feminino
    masc_row = gender_summary[gender_summary['G?nero Estimado'] == 'masculino']
    fem_row = gender_summary[gender_summary['G?nero Estimado'] == 'feminino']
    
    if not masc_row.empty and not fem_row.empty:
        masc_time = masc_row['Tempo Total (min)'].values[0]
        fem_time = fem_row['Tempo Total (min)'].values[0]
        diff_percent = ((masc_time - fem_time) / fem_time * 100) if fem_time > 0 else 0
        
        analysis_text += f"""
    ### ?? An?lise de Vi?s:
    """
        if diff_percent > 10:
            analysis_text += f"""
    - Pessoas identificadas como **masculino** t?m **{diff_percent:.1f}% mais tempo** que pessoas identificadas como feminino.
    - Isso pode indicar um **vi?s de g?nero** na organiza??o do evento.
    """
        elif diff_percent < -10:
            analysis_text += f"""
    - Pessoas identificadas como **feminino** t?m **{abs(diff_percent):.1f}% mais tempo** que pessoas identificadas como masculino.
    """
        else:
            analysis_text += f"""
    - A distribui??o de tempo entre g?neros est? **relativamente balanceada** (diferen?a de {abs(diff_percent):.1f}%).
    """
    
    analysis_text += """
    
    ### ?? Limita??es da An?lise:
    - A detec??o de g?nero ? baseada em **nomes** e pode conter erros
    - N?o captura identidades n?o-bin?rias adequadamente
    - Assume g?nero bin?rio o que ? uma simplifica??o problem?tica
    - Nomes internacionais podem ter classifica??o imprecisa
    - Esta an?lise ? um **indicador** e n?o uma verdade absoluta
    """
    
    return analysis_text, df, gender_summary, fig_pie, fig_bars


# Interface Gradio
with gr.Blocks(title="An?lise de Vi?s de G?nero - Cooperative AI Conference", theme=gr.themes.Soft()) as demo:
    gr.Markdown("""
    # ?? An?lise de Vi?s de G?nero em Confer?ncia
    
    ## Cooperative AI Conference - Platform Coop
    
    Esta ferramenta analisa a programa??o do evento [Cooperative AI](https://platform.coop/events/cooperativeai/program/) 
    e identifica poss?veis vieses de g?nero na distribui??o de tempo entre palestrantes.
    
    **Metodologia:**
    1. Extrai todas as sess?es e participantes do site do evento
    2. Calcula a dura??o de cada sess?o
    3. Estima o g?nero dos participantes baseado em seus primeiros nomes
    4. Analisa a distribui??o de tempo por g?nero estimado
    
    **Objetivo:** Verificar se h? vi?s de g?nero na aloca??o de tempo, especialmente se homens cis 
    recebem mais tempo devido ? organiza??o ser predominantemente masculina.
    
    ---
    """)
    
    analyze_btn = gr.Button("?? Analisar Programa??o", variant="primary", size="lg")
    
    with gr.Row():
        with gr.Column():
            analysis_output = gr.Markdown(label="An?lise")
        with gr.Column():
            pie_chart = gr.Plot(label="Distribui??o de Tempo por G?nero")
    
    bar_chart = gr.Plot(label="Compara??o de Tempo por G?nero")
    
    with gr.Accordion("?? Dados Detalhados por Participante", open=False):
        detailed_table = gr.Dataframe(label="Dados Completos")
    
    with gr.Accordion("?? Sum?rio por G?nero", open=False):
        summary_table = gr.Dataframe(label="Resumo Estat?stico")
    
    gr.Markdown("""
    ---
    ### ?? Notas Importantes:
    
    - **Limita??es ?ticas**: Esta an?lise assume g?nero bin?rio baseado em nomes, o que ? uma simplifica??o problem?tica.
    - **Contexto**: Desenvolvida sob perspectiva cr?tica e contracolonial para expor poss?veis vieses estruturais.
    - **Precis?o**: A detec??o autom?tica de g?nero por nome tem limita??es e pode conter erros.
    - **Uso**: Ferramenta para reflex?o e n?o como verdade absoluta.
    
    ---
    
    Desenvolvido por [Veronyka](https://huggingface.co/Veronyka) | 
    [C?digo-fonte](https://huggingface.co/spaces/Veronyka/coop-ai-conf-gender-bias-analysis/tree/main)
    """)
    
    def run_analysis():
        text, df, summary, pie, bars = analyze_conference_bias()
        return text, pie, bars, df, summary
    
    analyze_btn.click(
        fn=run_analysis,
        inputs=[],
        outputs=[analysis_output, pie_chart, bar_chart, detailed_table, summary_table]
    )

if __name__ == "__main__":
    demo.launch()
