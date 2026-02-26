import threading
from datetime import datetime
import os
import requests
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from configuracion import TELEGRAM_TOKEN, CHAT_ID
from constantes import obtener_ruta_recurso

def enviar_alerta_telegram(estado, x, z):
    def tarea():
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        if estado == "BATERIA_AGOTADA":
            mensaje = f"⚠️ ALERTA CRÍTICA: Dron sin batería.\n📍 Coordenadas de caída: X: {x:.1f}, Z: {z:.1f}"
        elif estado == "ROBADO":
            mensaje = f"🚨 ALERTA CRÍTICA: Dron interceptado y robado.\n📍 Últimas coordenadas: X: {x:.1f}, Z: {z:.1f}"
        else:
            mensaje = f"💥 ALERTA CRÍTICA: Dron accidentado.\n📍 Coordenadas de impacto: X: {x:.1f}, Z: {z:.1f}"
            
        try:
            requests.post(url, data={'chat_id': CHAT_ID, 'text': mensaje}, timeout=5)
        except:
            pass
            
    hilo = threading.Thread(target=tarea)
    hilo.daemon = True
    hilo.start()

def enviar_pdf_telegram(ruta_archivo, datos):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendDocument"
    caption = f"✅ REPORTE DE MISIÓN COMPLETADA\n\nTiempo: {datos['tiempo_final']:.1f}s\nSectores: {datos['sectores_verificados']}/{datos['total_objetivos']}\nLadrones Capturados: {datos['ladrones_arrestados']}/{datos['ladrones_totales']}\n\nSe adjunta el reporte táctico detallado en formato PDF."
    try:
        with open(ruta_archivo, 'rb') as f:
            respuesta = requests.post(url, data={'chat_id': CHAT_ID, 'caption': caption}, files={'document': f}, timeout=15)
            
        if respuesta.status_code == 200:
            if os.path.exists(ruta_archivo):
                os.remove(ruta_archivo)
    except Exception as e:
        pass

def construir_pdf(datos):
    fecha_actual = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nombre_archivo = f"Reporte_Mision_{fecha_actual}.pdf"
    doc = SimpleDocTemplate(nombre_archivo, pagesize=A4, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    elementos = []
    estilos = getSampleStyleSheet()
    
    try:
        ruta_logo = obtener_ruta_recurso("UPN_Logo.jpg")
        logo = Image(ruta_logo, width=90, height=90)
        logo.hAlign = 'CENTER'
        elementos.append(logo)
        elementos.append(Spacer(1, 10))
    except:
        pass

    estilo_titulo = ParagraphStyle('TituloDoc', parent=estilos['Heading1'], fontSize=18, textColor=colors.HexColor("#002B5C"), alignment=1, spaceAfter=20)
    estilo_subtitulo = ParagraphStyle('Subtitulo', parent=estilos['Heading2'], fontSize=14, textColor=colors.HexColor("#E5A91E"), spaceAfter=10)
    estilo_texto = estilos["Normal"]
    
    elementos.append(Paragraph("PROYECTO FINAL - UNIVERSIDAD PRIVADA DEL NORTE (UPN)", estilo_subtitulo))
    elementos.append(Paragraph("Reporte Oficial de Operación de Vigilancia", estilo_titulo))
    elementos.append(Paragraph(f"<b>Fecha de Operación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", estilo_texto))
    elementos.append(Spacer(1, 15))
    
    elementos.append(Paragraph("1. Resumen Ejecutivo", estilo_subtitulo))
    datos_resumen = [
        ["Estado de Misión", "COMPLETADA CON ÉXITO"],
        ["Tiempo Total", f"{datos['tiempo_final']:.2f} segundos"],
        ["Batería Consumida", f"{datos['bateria_consumida']:.1f} / 500.0 unidades"],
        ["Civiles Monitoreados", str(datos['npcs_totales'])],
        ["Sectores Verificados", f"{datos['sectores_verificados']} / {datos['total_objetivos']}"],
        ["Tasa de Captura", f"{datos['ladrones_arrestados']} de {datos['ladrones_totales']} ladrones"]
    ]
    tabla_resumen = Table(datos_resumen, colWidths=[200, 300])
    tabla_resumen.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), colors.HexColor("#F0F0F0")),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.black),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey)
    ]))
    elementos.append(tabla_resumen)
    elementos.append(Spacer(1, 20))
    
    elementos.append(Paragraph("2. Historial de Patrullaje de Sectores", estilo_subtitulo))
    datos_sectores = [["N° Sector", "Coordenada X", "Coordenada Z", "Tiempo de Verificación"]]
    for sec in datos['registro_sectores']:
        datos_sectores.append([str(sec['orden']), f"{sec['x']:.2f}", f"{sec['z']:.2f}", f"{sec['t']:.2f} seg"])
    tabla_sectores = Table(datos_sectores, colWidths=[100, 130, 130, 140])
    tabla_sectores.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#002B5C")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.white])
    ]))
    elementos.append(tabla_sectores)
    elementos.append(Spacer(1, 20))
    
    elementos.append(Paragraph("3. Registro Táctico de Intervenciones", estilo_subtitulo))
    if len(datos['registro_arrestos']) > 0:
        datos_arrestos = [["N° Interv.", "Sector", "Coordenada X", "Coordenada Z", "Tiempo"]]
        for i, arr in enumerate(datos['registro_arrestos']):
            datos_arrestos.append([
                f"Arresto #{i+1}", 
                f"Sector {arr.get('sector', 'N/A')}", 
                f"{arr['x']:.2f}", 
                f"{arr['z']:.2f}", 
                f"{arr['t']:.2f} seg"
            ])
            
        tabla_arrestos = Table(datos_arrestos, colWidths=[80, 80, 110, 110, 120])
        tabla_arrestos.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#8B0000")),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.whitesmoke, colors.white])
        ]))
        elementos.append(tabla_arrestos)
    else:
        elementos.append(Paragraph("No se registraron intervenciones policiales durante la misión.", estilo_texto))
        
    try:
        doc.build(elementos)
        enviar_pdf_telegram(nombre_archivo, datos)
    except:
        pass

def generar_reporte(dron, total_objetivos):
    datos_mision = {
        'tiempo_final': dron.tiempo_final,
        'bateria_consumida': dron.bateria_consumida,
        'npcs_totales': dron.npcs_totales,
        'sectores_verificados': dron.sectores_verificados,
        'total_objetivos': total_objetivos,
        'ladrones_arrestados': dron.ladrones_arrestados,
        'ladrones_totales': dron.ladrones_totales,
        'registro_sectores': dron.registro_sectores.copy(),
        'registro_arrestos': dron.registro_arrestos.copy()
    }
    hilo = threading.Thread(target=construir_pdf, args=(datos_mision,))
    hilo.daemon = True
    hilo.start()