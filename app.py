import gradio as gr
import pandas as pd
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import gender_guesser.detector as gender
import plotly.express as px
import plotly.graph_objects as go
import re

class GenderResolver:
    """Resolve g?nero usando m?ltiplas estrat?gias - APENAS masculino ou feminino"""
    def __init__(self):
        self.detector = gender.Detector()
        self.cache = {}
        
        # Dicion?rio manual baseado em pesquisa dos nomes da confer?ncia
        self.manual_overrides = {
            'Itir': 'feminino', 'Trebor': 'masculino', 'Morshed': 'masculino',
            'Oktay': 'masculino', 'Jeongone': 'feminino', 'Akkanut': 'masculino',
            'Vangelis': 'masculino', 'Dorleta': 'feminino', 'Ganesh': 'masculino',
            'Uygar': 'masculino', 'Orkun': 'masculino', 'Alper': 'masculino',
            'Ferit': 'masculino', 'Serkan': 'masculino', 'Hatice': 'feminino',
            'Nil': 'feminino', 'Rana': 'feminino', 'Selin': 'feminino',
            'Bar??': 'masculino', 'Baris': 'masculino', 'Yuliy': 'masculino', 
            'Kenzo': 'masculino', 'Anne-Pauline': 'feminino', 'Tara': 'feminino', 
            'Lila': 'feminino', 'Can': 'masculino', '?ngel': 'masculino',
        }
    
    def clean_name(self, full_name):
        full_name = full_name.strip()
        titles = ['Dr.', 'Prof.', 'Mr.', 'Mrs.', 'Ms.', 'Miss', 'Mx.']
        for title in titles:
            full_name = full_name.replace(title, '').strip()
        first_name = full_name.split()[0] if full_name else ""
        first_name = re.sub(r'[()"]', '', first_name)
        return first_name
    
    def analyze_gender(self, full_name):
        first_name = self.clean_name(full_name)
        
        if not first_name:
            return 'masculino'
        
        if first_name in self.cache:
            return self.cache[first_name]
        
        # 1. Verificar manual override primeiro
        if first_name in self.manual_overrides:
            result = self.manual_overrides[first_name]
            self.cache[first_name] = result
            return result
        
        # 2. Tentar gender_guesser
        guess = self.detector.get_gender(first_name)
        
        if guess in ['male', 'mostly_male']:
            result = 'masculino'
        elif guess in ['female', 'mostly_female']:
            result = 'feminino'
        else:
            # 3. Fallback: heur?stica por termina??o
            # Muitos nomes femininos terminam em 'a', 'e', 'i'
            if first_name[-1].lower() in ['a', 'e', 'i'] and len(first_name) > 3:
                result = 'feminino'
            else:
                result = 'masculino'
        
        self.cache[first_name] = result
        return result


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
        
        for session in session_items:
            time_elem = session.find('time', class_='session__time')
            if not time_elem:
                continue
            
            time_str = time_elem.get('datetime', '')
            title_elem = session.find('p', class_='session__title')
            title = title_elem.get_text(strip=True) if title_elem else "Sem t?tulo"
            
            participants_elem = session.find('p', class_='session__participants')
            participants = []
            if participants_elem:
                participants_text = participants_elem.get_text(strip=True)
                participants = [p.strip() for p in participants_text.split(',') if p.strip()]
            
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
                duration = (next_time - current_time).total_seconds() / 60
            else:
                duration = 60
            
            sessions[i]['duration_minutes'] = duration
            sessions[i]['time_formatted'] = current_time.strftime('%d/%m/%Y %H:%M')
        
        return sessions
    
    except Exception as e:
        return {"error": str(e)}


def analyze_conference_bias():
    """
    Analisa poss?vel vi?s de g?nero na distribui??o de tempo por palestrante
    """
    sessions = scrape_conference_program()
    
    if isinstance(sessions, dict) and 'error' in sessions:
        return f"Erro ao extrair dados: {sessions['error']}", None, None, None
    
    # Inicializar resolver
    resolver = GenderResolver()
    
    # Criar lista detalhada de participantes com tempo
    participants_data = []
    
    for session in sessions:
        if session['participants']:
            time_per_person = session['duration_minutes'] / len(session['participants'])
            
            for participant in session['participants']:
                gender_guess = resolver.analyze_gender(participant)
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
    
    # Converter tempo para horas
    gender_summary['Tempo Total (horas)'] = (gender_summary['Tempo Total (min)'] / 60).round(2)
    
    # Gr?fico de pizza
    fig_pie = px.pie(
        gender_summary, 
        values='Tempo Total (min)', 
        names='G?nero Estimado',
        title='Distribui??o de Tempo Total por G?nero Estimado',
        color_discrete_map={
            'masculino': '#4A90E2',
            'feminino': '#E94B8B'
        }
    )
    
    # Gr?fico de barras
    fig_bars = go.Figure()
    
    colors_map = {'masculino': '#4A90E2', 'feminino': '#E94B8B'}
    bar_colors = [colors_map.get(g, '#95A5A6') for g in gender_summary['G?nero Estimado']]
    
    fig_bars.add_trace(go.Bar(
        name='Tempo Total (horas)',
        x=gender_summary['G?nero Estimado'],
        y=gender_summary['Tempo Total (horas)'],
        marker_color=bar_colors
    ))
    
    fig_bars.update_layout(
        title='Tempo Total de Participa??o por G?nero',
        xaxis_title='G?nero Estimado',
        yaxis_title='Tempo Total (horas)',
        showlegend=False
    )
    
    # Estat?sticas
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
    
    # Calcular diferen?a entre masculino e feminino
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
    - Isso indica um **VI?S DE G?NERO SIGNIFICATIVO** na organiza??o do evento.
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
    - **Assume g?nero bin?rio** (masculino/feminino) - simplifica??o problem?tica
    - N?o captura identidades n?o-bin?rias, transg?nero ou de g?nero diverso
    - Classifica??o baseada em nome ? identidade de g?nero real
    - Esta an?lise ? um **indicador aproximado** e n?o uma verdade absoluta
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
    3. Estima o g?nero dos participantes baseado em seus nomes (masculino ou feminino)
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
    - **Precis?o**: A detec??o autom?tica de g?nero por nome tem limita??es significativas.
    - **Uso**: Ferramenta para reflex?o e n?o como verdade absoluta sobre identidades.
    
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
