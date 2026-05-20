"""Componentes de la interfaz Streamlit"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta


class DashboardComponents:
    """Componentes reutilizables del dashboard"""
    
    @staticmethod
    def render_kpi_cards(generation_total_mw, demand_mw, frequency, voltage_pu, 
                        deficit_mw, reserve_margin_percent):
        """Renderiza tarjetas KPI principales"""
        
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        with col1:
            st.metric(
                "Generación Total",
                f"{generation_total_mw:.0f} MW",
                delta=f"{(generation_total_mw - demand_mw):+.0f} MW"
            )
        
        with col2:
            st.metric(
                "Demanda",
                f"{demand_mw:.0f} MW",
                delta=None
            )
        
        with col3:
            color = "🔴" if frequency < 59.5 else "🟢"
            st.metric(
                "Frecuencia",
                f"{frequency:.2f} Hz",
                delta=f"{(frequency - 60.0):+.2f}",
            )
        
        with col4:
            voltage_delta = (voltage_pu - 1.0) * 100
            st.metric(
                "Voltaje",
                f"{voltage_pu:.3f} pu",
                delta=f"{voltage_delta:+.1f}%"
            )
        
        with col5:
            st.metric(
                "Déficit",
                f"{max(0, deficit_mw):.0f} MW",
                delta=f"{max(0, deficit_mw):.0f}"
            )
        
        with col6:
            st.metric(
                "Margen Operativo",
                f"{reserve_margin_percent:.1f}%",
                delta=None
            )
    
    @staticmethod
    def render_generation_mix_chart(generation_by_type):
        """Gráfico de composición de generación"""
        
        # Preparar datos
        types = list(generation_by_type.keys())
        values = list(generation_by_type.values())
        
        # Colores por tipo
        colors = {
            'Hidroeléctrica': '#3b82f6',
            'Térmica': '#f59e0b',
            'Solar': '#fbbf24',
            'Eólica': '#10b981',
            'Biomasa': '#14b8a6',
        }
        
        fig = go.Figure(data=[
            go.Pie(
                labels=types,
                values=values,
                marker=dict(colors=[colors.get(t, '#808080') for t in types]),
                textposition='inside',
                textinfo='label+percent',
                hovertemplate='<b>%{label}</b><br>%{value:.0f} MW<br>%{percent}<extra></extra>',
            )
        ])
        
        fig.update_layout(
            title="Composición de Generación Actual",
            height=400,
            showlegend=True,
            font=dict(size=11),
        )
        
        return fig
    
    @staticmethod
    def render_generation_vs_demand(hours, generation_curve, demand_curve, 
                                    current_hour=None):
        """Gráfico de generación vs demanda 24h"""
        
        fig = go.Figure()
        
        # Demanda
        fig.add_trace(go.Scatter(
            x=hours,
            y=demand_curve,
            name='Demanda',
            line=dict(color='#ef4444', width=2),
            fill=None,
        ))
        
        # Generación
        fig.add_trace(go.Scatter(
            x=hours,
            y=generation_curve,
            name='Generación',
            line=dict(color='#10b981', width=2),
            fill='tonexty',
            fillcolor='rgba(16, 185, 129, 0.2)',
        ))
        
        # Marcar déficit (si aplica)
        deficit = demand_curve - generation_curve
        deficit_hours = hours[deficit > 0] if np.any(deficit > 0) else []
        if len(deficit_hours) > 0:
            deficit_values = deficit[deficit > 0]
            fig.add_trace(go.Scatter(
                x=deficit_hours,
                y=demand_curve[deficit > 0],
                name='Déficit',
                line=dict(color='#ef4444', width=0),
                fill='tonexty',
                fillcolor='rgba(239, 68, 68, 0.3)',
            ))
        
        # Línea de hora actual
        if current_hour is not None:
            fig.add_vline(
                x=current_hour,
                line_dash='dash',
                line_color='#6366f1',
                annotation_text='Hora Actual',
                annotation_position='top left',
            )
        
        fig.update_layout(
            title='Curva de Generación vs Demanda (24h)',
            xaxis_title='Hora del Día',
            yaxis_title='Potencia (MW)',
            height=400,
            hovermode='x unified',
            legend=dict(yanchor='top', y=0.99, xanchor='right', x=0.99),
            xaxis=dict(tickformat='.0f', ticksuffix='h'),
        )
        
        return fig
    
    @staticmethod
    def render_frequency_timeline(frequency_history, time_points):
        """Gráfico de evolución de frecuencia"""
        
        fig = go.Figure()
        
        # Frecuencia
        fig.add_trace(go.Scatter(
            x=time_points,
            y=frequency_history,
            name='Frecuencia',
            line=dict(color='#3b82f6', width=2),
            mode='lines',
        ))
        
        # Líneas de referencia
        fig.add_hline(
            y=60.0,
            line_dash='dash',
            line_color='#10b981',
            annotation_text='Nominal (60 Hz)',
            annotation_position='right',
        )
        
        fig.add_hline(
            y=59.5,
            line_dash='dash',
            line_color='#f59e0b',
            annotation_text='Alerta (59.5 Hz)',
            annotation_position='right',
        )
        
        fig.add_hline(
            y=59.2,
            line_dash='dash',
            line_color='#ef4444',
            annotation_text='UFLS Trigger (59.2 Hz)',
            annotation_position='right',
        )
        
        fig.update_layout(
            title='Evolución de Frecuencia del Sistema',
            xaxis_title='Tiempo',
            yaxis_title='Frecuencia (Hz)',
            height=350,
            hovermode='x unified',
            yaxis=dict(range=[58.0, 61.0]),
        )
        
        return fig
    
    @staticmethod
    def render_zone_impact_table(zone_data):
        """Tabla de impacto por zona"""
        
        df_display = zone_data.copy()
        df_display['load_to_disconnect_mw'] = df_display['load_to_disconnect_mw'].round(0).astype(int)
        df_display['estimated_zone_load_mw'] = df_display['estimated_zone_load_mw'].round(0).astype(int)
        
        return df_display[['zone', 'population_millions', 'estimated_zone_load_mw', 
                          'load_to_disconnect_mw', 'estimated_people_affected']]
    
    @staticmethod
    def render_ufls_visual_bar(ufls_status, system_load_mw):
        """
        Renderiza barra visual del esquema UFLS por etapa
        
        Args:
            ufls_status: dict con estado UFLS
            system_load_mw: carga del sistema en MW
        """
        
        from config import UFLS_STAGES
        
        if not ufls_status['active_stages']:
            st.markdown("#### Estado UFLS")
            st.success("✅ **Sistema Estable** - Esquema UFLS inactivo")
            return
        
        st.markdown("#### Esquema UFLS Activado")
        
        # Crear tabla de etapas
        etapas_data = []
        colors_bar = {'inactive': '#e5e7eb', 'active': '#ef4444'}
        
        for stage_num in sorted(UFLS_STAGES.keys()):
            stage_config = UFLS_STAGES[stage_num]
            is_active = stage_num in ufls_status['active_stages']
            
            mw_to_shed = (system_load_mw * stage_config['load_shed_percent']) / 100
            
            etapas_data.append({
                'etapa': f"Etapa {stage_num}",
                'frecuencia': f"{stage_config['frequency']} Hz",
                'carga_desc': f"{stage_config['load_shed_percent']}%",
                'mw_aprox': f"{mw_to_shed:.0f} MW",
                'zonas': ', '.join(stage_config['zones']),
                'estado': '🔴 ACTIVA' if is_active else '⚪ Inactiva',
                'color_estado': 'red' if is_active else 'gray'
            })
        
        # Mostrar tabla de etapas
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("**Tabla de Etapas UFLS:**")
            
            df_etapas = pd.DataFrame(etapas_data)
            
            # Crear tabla con colores
            html_table = "<table style='width:100%; border-collapse: collapse;'>"
            html_table += "<tr style='background-color: #f3f4f6;'>"
            html_table += "<th style='padding: 10px; border: 1px solid #d1d5db; text-align: left;'>Etapa</th>"
            html_table += "<th style='padding: 10px; border: 1px solid #d1d5db; text-align: left;'>Frecuencia</th>"
            html_table += "<th style='padding: 10px; border: 1px solid #d1d5db; text-align: left;'>% Carga</th>"
            html_table += "<th style='padding: 10px; border: 1px solid #d1d5db; text-align: left;'>MW Aprox</th>"
            html_table += "<th style='padding: 10px; border: 1px solid #d1d5db; text-align: left;'>Estado</th>"
            html_table += "</tr>"
            
            for idx, row in df_etapas.iterrows():
                bg_color = "#fee2e2" if row['color_estado'] == 'red' else "#f9fafb"
                html_table += f"<tr style='background-color: {bg_color};'>"
                html_table += f"<td style='padding: 10px; border: 1px solid #d1d5db;'>{row['etapa']}</td>"
                html_table += f"<td style='padding: 10px; border: 1px solid #d1d5db;'>{row['frecuencia']}</td>"
                html_table += f"<td style='padding: 10px; border: 1px solid #d1d5db;'>{row['carga_desc']}</td>"
                html_table += f"<td style='padding: 10px; border: 1px solid #d1d5db;'>{row['mw_aprox']}</td>"
                html_table += f"<td style='padding: 10px; border: 1px solid #d1d5db;'>{row['estado']}</td>"
                html_table += "</tr>"
            
            html_table += "</table>"
            st.markdown(html_table, unsafe_allow_html=True)
        
        with col2:
            st.markdown("**Resumen:**")
            total_shed = sum([(UFLS_STAGES[s]['load_shed_percent'] * system_load_mw / 100) 
                            for s in ufls_status['active_stages']])
            st.metric("MW Desconectados", f"{total_shed:.0f} MW")
            st.metric("% Carga", f"{(total_shed/system_load_mw*100):.1f}%")
            st.metric("Etapas", len(ufls_status['active_stages']))
        
        # Mostrar barra visual por zona
        st.markdown("**Desconexión de Carga por Zona:**")
        
        if ufls_status['affected_zones']:
            df_zones = pd.DataFrame({
                'zona': ufls_status['affected_zones'],
                'carga_desc_mw': [ufls_status['total_load_shed_mw'] / len(ufls_status['affected_zones'])] * len(ufls_status['affected_zones'])
            })
            
            fig_zones = go.Figure(data=[
                go.Bar(
                    y=df_zones['zona'],
                    x=df_zones['carga_desc_mw'],
                    orientation='h',
                    marker=dict(color='#ef4444'),
                    text=df_zones['carga_desc_mw'].round(0).astype(str) + ' MW',
                    textposition='outside',
                )
            ])
            
            fig_zones.update_layout(
                title="Carga Desconectada por Zona",
                xaxis_title="MW Desconectados",
                yaxis_title="Zona",
                height=300,
                showlegend=False,
            )
            
            st.plotly_chart(fig_zones, use_container_width=True)
    
    @staticmethod
    def calculate_dynamic_generation_factor(plant_type, hour, is_active=True):
        """
        Calcula factor de generación dinámico según tipo de planta y hora
        
        Args:
            plant_type: Tipo de planta (Hidroeléctrica, Térmica, Solar, Eólica, Biomasa)
            hour: Hora del día (0-23)
            is_active: Si está activa o no
        
        Returns:
            Factor de generación (0-1)
        """
        
        if not is_active:
            return 0.0
        
        if plant_type == "Hidroeléctrica":
            # Hidroeléctricas son estables, ~85-92% de capacidad según hora
            base_factor = 0.88
            variation = 0.04 * np.sin(2 * np.pi * (hour - 6) / 24)  # Varía con la hora
            return max(0.80, min(0.95, base_factor + variation))
        
        elif plant_type == "Térmica":
            # Térmicas siguen la demanda, máximo en horas pico (14-20)
            if 6 <= hour <= 22:
                peak_factor = 0.4 + 0.55 * np.sin(np.pi * (hour - 6) / 16)
            else:
                peak_factor = 0.25  # Mínimo nocturno
            return max(0.20, min(0.98, peak_factor))
        
        elif plant_type == "Solar":
            # Solar solo genera de día (6-18)
            if 6 <= hour <= 18:
                solar_factor = np.sin(np.pi * (hour - 6) / 12)
                return max(0.0, min(1.0, solar_factor))
            else:
                return 0.0
        
        elif plant_type == "Eólica":
            # Eólica tiene variabilidad, pero más constante que solar
            # Asume mejor recurso en horas nocturnas y mañana
            wind_factor = 0.35 + 0.35 * np.sin(2 * np.pi * (hour + 4) / 24)
            return max(0.15, min(0.85, wind_factor))
        
        else:  # Biomasa
            # Biomasa es muy constante (~85%)
            return 0.85
    
    @staticmethod
    def render_control_panel():
        """Panel de controles de simulación - Ubicado en la parte superior"""
        
        # ========== SECCIÓN 1: ESTADO DE CENTRALES ==========
        st.markdown("## ⚙️ Controles del Sistema")
        
        col_hydro, col_thermal, col_renewable, col_spacer = st.columns([1, 1, 1, 2])
        
        with col_hydro:
            st.markdown("**Estado de Centrales**")
            hydroelectric_enabled = st.toggle(
                "🔵 Hidroeléctrica",
                value=True,
                key="hydro_enabled"
            )
        
        with col_thermal:
            thermal_enabled = st.toggle(
                "🟠 Térmica",
                value=True,
                key="thermal_enabled"
            )
        
        with col_renewable:
            renewable_enabled = st.toggle(
                "🟢 Renovable",
                value=True,
                key="renewable_enabled"
            )
        
        st.divider()
        
        # ========== SECCIÓN 2: AJUSTE DE DEMANDA ==========
        col_demand_pct, col_demand_mw, col_spacer2 = st.columns([2, 2, 1])
        
        with col_demand_pct:
            st.markdown("**Ajuste de Demanda (%)**")
            demand_adjustment = st.slider(
                "Cambio de Demanda (%)",
                min_value=-30,
                max_value=+30,
                value=0,
                step=1,
                key="demand_adjustment",
                label_visibility="collapsed"
            )
        
        with col_demand_mw:
            st.markdown("**Ajuste de Demanda (MW)**")
            demand_mw_adjustment = st.number_input(
                "Cambio de Demanda (MW)",
                min_value=-500,
                max_value=+500,
                value=0,
                step=50,
                key="demand_mw_adjustment",
                label_visibility="collapsed"
            )
        
        st.divider()
        
        # ========== SECCIÓN 3: AÑADIR NUEVA CENTRAL ==========
        with st.expander("➕ Agregar Nueva Central"):
            col_name, col_type, col_capacity = st.columns(3)
            
            with col_name:
                plant_name = st.text_input("Nombre de la Central", key="new_plant_name")
            
            with col_type:
                plant_type = st.selectbox(
                    "Tipo de Energía",
                    ["Hidroeléctrica", "Térmica", "Solar", "Eólica", "Biomasa"],
                    key="new_plant_type"
                )
            
            with col_capacity:
                capacity_mw = st.number_input(
                    "Capacidad (MW)",
                    min_value=1,
                    max_value=2000,
                    value=100,
                    step=10,
                    key="new_plant_capacity"
                )
            
            col_lat, col_lon, col_btn = st.columns(3)
            
            with col_lat:
                latitude = st.number_input(
                    "Latitud (WGS84)",
                    min_value=-6.0,
                    max_value=2.0,
                    value=-1.8,
                    step=0.1,
                    key="new_plant_lat"
                )
            
            with col_lon:
                longitude = st.number_input(
                    "Longitud (WGS84)",
                    min_value=-82.0,
                    max_value=-75.0,
                    value=-78.0,
                    step=0.1,
                    key="new_plant_lon"
                )
            
            with col_btn:
                st.markdown("")  # Espaciador vertical
                add_plant_btn = st.button("✅ Agregar Central", key="add_plant", use_container_width=True)
        
        st.divider()
        
        return {
            'hydroelectric_enabled': hydroelectric_enabled,
            'thermal_enabled': thermal_enabled,
            'renewable_enabled': renewable_enabled,
            'demand_adjustment_percent': demand_adjustment,
            'demand_adjustment_mw': demand_mw_adjustment,
            'new_plant': {
                'name': plant_name,
                'type': plant_type,
                'capacity_mw': capacity_mw,
                'latitude': latitude,
                'longitude': longitude,
                'add': add_plant_btn,
            }
        }
