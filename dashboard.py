"""
Stretch Goal: Evaluation Dashboard
Streamlit dashboard for metrics visualization.
"""

import streamlit as st
import pandas as pd
import json
import os
from pathlib import Path
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def load_metrics():
    """Load metrics from log files."""
    metrics = {
        "chat_metrics": [],
        "rag_metrics": [],
        "agent_metrics": [],
        "code_assistant_metrics": []
    }
    
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Load chat metrics
    chat_log = logs_dir / "chat_metrics.json"
    if chat_log.exists():
        try:
            with open(chat_log) as f:
                data = json.load(f)
                metrics["chat_metrics"] = data if isinstance(data, list) else [data]
        except:
            pass
    
    # Load RAG metrics
    rag_log = logs_dir / "rag_metrics.json"
    if rag_log.exists():
        try:
            with open(rag_log) as f:
                data = json.load(f)
                metrics["rag_metrics"] = data if isinstance(data, list) else [data]
        except:
            pass
    
    # Load agent metrics
    agent_log = logs_dir / "agent_metrics.json"
    if agent_log.exists():
        try:
            with open(agent_log) as f:
                data = json.load(f)
                metrics["agent_metrics"] = data if isinstance(data, list) else [data]
        except:
            pass
    
    # Load code assistant metrics
    code_log = logs_dir / "code_assistant_metrics.json"
    if code_log.exists():
        try:
            with open(code_log) as f:
                data = json.load(f)
                metrics["code_assistant_metrics"] = data if isinstance(data, list) else [data]
        except:
            pass
    
    return metrics


def main():
    st.set_page_config(
        page_title="Datacom AI Assessment Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS
    st.markdown("""
        <style>
        .metric-card {
            background-color: #f0f2f6;
            padding: 20px;
            border-radius: 10px;
            margin: 10px 0;
        }
        .success-metric {
            color: #28a745;
            font-weight: bold;
        }
        .failure-metric {
            color: #dc3545;
            font-weight: bold;
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.title("📊 Datacom AI Assessment Dashboard")
    st.markdown("*Real-time metrics and performance analytics*")
    st.markdown("---")
    
    # Add refresh button
    col1, col2 = st.columns([6, 1])
    with col2:
        if st.button("🔄 Refresh", use_container_width=True):
            st.rerun()
    
    metrics = load_metrics()
    
    # Sidebar
    st.sidebar.title("📍 Navigation")
    st.sidebar.markdown("---")
    page = st.sidebar.radio(
        "Select View",
        [
            "📈 Overview",
            "💬 Chat Metrics",
            "🔍 RAG Performance",
            "🤖 Agent Performance",
            "💻 Code Assistant"
        ]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📊 Quick Stats")
    st.sidebar.metric("Chat Interactions", len(metrics["chat_metrics"]))
    st.sidebar.metric("RAG Queries", len(metrics["rag_metrics"]))
    st.sidebar.metric("Agent Plans", len(metrics["agent_metrics"]))
    st.sidebar.metric("Code Tasks", len(metrics["code_assistant_metrics"]))
    
    if page == "📈 Overview":
        show_overview(metrics)
    elif page == "💬 Chat Metrics":
        show_chat_metrics(metrics)
    elif page == "🔍 RAG Performance":
        show_rag_performance(metrics)
    elif page == "🤖 Agent Performance":
        show_agent_performance(metrics)
    elif page == "💻 Code Assistant":
        show_code_assistant(metrics)
    
    # Footer
    st.markdown("---")
    st.markdown("""
        <div style='text-align: center; color: #666;'>
            <strong>Datacom AI Assessment</strong> | Built with Streamlit & Plotly | 
            <a href='https://github.com' target='_blank'>View on GitHub</a>
        </div>
    """, unsafe_allow_html=True)


def show_overview(metrics):
    """Display overview dashboard."""
    st.header("📈 System Overview")
    
    # Top metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_interactions = sum(len(v) for v in metrics.values())
        st.metric("Total Interactions", total_interactions, delta=None)
    
    with col2:
        if metrics["chat_metrics"]:
            total_cost = sum(m.get("cost", 0) for m in metrics["chat_metrics"])
            st.metric("Total Cost", f"${total_cost:.4f}")
        else:
            st.metric("Total Cost", "$0.00")
    
    with col3:
        if metrics["agent_metrics"]:
            success_rate = sum(m.get("success", False) for m in metrics["agent_metrics"]) / len(metrics["agent_metrics"])
            st.metric("Agent Success Rate", f"{success_rate:.1%}")
        else:
            st.metric("Agent Success Rate", "N/A")
    
    with col4:
        if metrics["rag_metrics"]:
            avg_retrieval = sum(m.get("retrieval_time_ms", 0) for m in metrics["rag_metrics"]) / len(metrics["rag_metrics"])
            st.metric("Avg RAG Retrieval", f"{avg_retrieval:.0f}ms")
        else:
            st.metric("Avg RAG Retrieval", "N/A")
    
    st.markdown("---")
    
    # Activity timeline
    st.subheader("📅 Activity Timeline")
    
    all_events = []
    for metric_type, metric_list in metrics.items():
        for m in metric_list:
            if "timestamp" in m:
                all_events.append({
                    "timestamp": m["timestamp"],
                    "type": metric_type.replace("_metrics", "").upper(),
                    "details": str(m)[:50] + "..."
                })
    
    if all_events:
        df_events = pd.DataFrame(all_events)
        df_events["timestamp"] = pd.to_datetime(df_events["timestamp"])
        df_events = df_events.sort_values("timestamp", ascending=False)
        
        st.dataframe(df_events[["timestamp", "type"]], use_container_width=True, height=300)
    else:
        st.info("No activity data available. Run the AI components to generate metrics.")


def show_chat_metrics(metrics):
    """Display chat metrics page."""
    st.header("💬 Chat Metrics: Latency & Cost Over Time")
    
    if metrics["chat_metrics"]:
        df = pd.DataFrame(metrics["chat_metrics"])
        
        # Convert timestamp if available
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.sort_values("timestamp")
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Interactions", len(df))
        
        with col2:
            total_cost = df["cost"].sum() if "cost" in df.columns else 0
            st.metric("Total Cost", f"${total_cost:.4f}")
        
        with col3:
            avg_latency = df["latency_ms"].mean() if "latency_ms" in df.columns else 0
            st.metric("Avg Latency", f"{avg_latency:.0f}ms")
        
        with col4:
            avg_tokens = df["total_tokens"].mean() if "total_tokens" in df.columns else 0
            st.metric("Avg Tokens", f"{avg_tokens:.0f}")
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            if "latency_ms" in df.columns:
                fig_latency = px.line(
                    df,
                    x=df.index if "timestamp" not in df.columns else "timestamp",
                    y="latency_ms",
                    title="⏱️ Latency Over Time",
                    labels={"latency_ms": "Latency (ms)"},
                    markers=True
                )
                fig_latency.update_layout(showlegend=False)
                st.plotly_chart(fig_latency, use_container_width=True)
        
        with col2:
            if "cost" in df.columns:
                fig_cost = px.line(
                    df,
                    x=df.index if "timestamp" not in df.columns else "timestamp",
                    y="cost",
                    title="💰 Cost Over Time",
                    labels={"cost": "Cost (USD)"},
                    markers=True
                )
                fig_cost.update_layout(showlegend=False)
                st.plotly_chart(fig_cost, use_container_width=True)
        
        # Token distribution
        if "prompt_tokens" in df.columns and "completion_tokens" in df.columns:
            st.subheader("📊 Token Distribution")
            
            fig_tokens = go.Figure()
            fig_tokens.add_trace(go.Bar(
                name="Prompt Tokens",
                x=df.index,
                y=df["prompt_tokens"]
            ))
            fig_tokens.add_trace(go.Bar(
                name="Completion Tokens",
                x=df.index,
                y=df["completion_tokens"]
            ))
            fig_tokens.update_layout(barmode='stack', title="Token Usage by Interaction")
            st.plotly_chart(fig_tokens, use_container_width=True)
        
        # Detailed data table
        with st.expander("📋 View Detailed Data"):
            st.dataframe(df, use_container_width=True)
    
    else:
        st.info("No chat metrics available. Run `./venv/bin/python chat.py` to generate metrics.")


def show_rag_performance(metrics):
    """Display RAG performance metrics."""
    st.header("🔍 RAG Retrieval Performance")
    
    if metrics["rag_metrics"]:
        df = pd.DataFrame(metrics["rag_metrics"])
        
        # Convert timestamp
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.sort_values("timestamp")
        
        # Summary metrics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_queries = len(df)
            st.metric("Total Queries", total_queries)
        
        with col2:
            avg_retrieval = df["retrieval_time_ms"].mean() if "retrieval_time_ms" in df.columns else 0
            st.metric("Avg Retrieval Time", f"{avg_retrieval:.1f}ms",
                     delta=f"{300 - avg_retrieval:.0f}ms under target" if avg_retrieval < 300 else None)
        
        with col3:
            if "accuracy" in df.columns:
                avg_accuracy = df["accuracy"].mean()
                st.metric("Avg Accuracy", f"{avg_accuracy:.1%}")
            else:
                st.metric("Avg Accuracy", "N/A")
        
        st.markdown("---")
        
        # Retrieval time distribution
        if "retrieval_time_ms" in df.columns:
            col1, col2 = st.columns(2)
            
            with col1:
                fig_retrieval = px.line(
                    df,
                    x=df.index if "timestamp" not in df.columns else "timestamp",
                    y="retrieval_time_ms",
                    title="⏱️ Retrieval Time Over Time",
                    labels={"retrieval_time_ms": "Time (ms)"},
                    markers=True
                )
                # Add 300ms threshold line
                fig_retrieval.add_hline(y=300, line_dash="dash", line_color="red",
                                       annotation_text="300ms Target")
                st.plotly_chart(fig_retrieval, use_container_width=True)
            
            with col2:
                fig_hist = px.histogram(
                    df,
                    x="retrieval_time_ms",
                    title="📊 Retrieval Time Distribution",
                    labels={"retrieval_time_ms": "Time (ms)"},
                    nbins=20
                )
                st.plotly_chart(fig_hist, use_container_width=True)
        
        # Accuracy curve if available
        if "accuracy" in df.columns:
            st.subheader("📈 Accuracy Curve")
            
            fig_accuracy = px.line(
                df,
                x=df.index,
                y="accuracy",
                title="Retrieval Accuracy Over Time",
                labels={"accuracy": "Accuracy"},
                markers=True
            )
            fig_accuracy.update_yaxes(tickformat=".0%")
            st.plotly_chart(fig_accuracy, use_container_width=True)
        
        # Detailed data
        with st.expander("📋 View Detailed Data"):
            st.dataframe(df, use_container_width=True)
    
    else:
        st.info("No RAG metrics available. Run `./venv/bin/python rag_qa.py` to generate metrics.")


def show_agent_performance(metrics):
    """Display planning agent performance."""
    st.header("🤖 Planning Agent: Success/Failure Breakdown")
    
    if metrics["agent_metrics"]:
        df = pd.DataFrame(metrics["agent_metrics"])
        
        # Convert timestamp
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.sort_values("timestamp")
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_plans = len(df)
            st.metric("Total Plans", total_plans)
        
        with col2:
            if "success" in df.columns:
                success_count = df["success"].sum()
                st.metric("Successful", success_count, delta=f"{success_count}/{total_plans}")
            else:
                st.metric("Successful", "N/A")
        
        with col3:
            if "success" in df.columns:
                success_rate = df["success"].mean()
                st.metric("Success Rate", f"{success_rate:.1%}")
            else:
                st.metric("Success Rate", "N/A")
        
        with col4:
            if "iterations" in df.columns:
                avg_iterations = df["iterations"].mean()
                st.metric("Avg Iterations", f"{avg_iterations:.1f}")
            else:
                st.metric("Avg Iterations", "N/A")
        
        st.markdown("---")
        
        # Success/Failure breakdown
        if "success" in df.columns:
            col1, col2 = st.columns(2)
            
            with col1:
                # Pie chart
                success_counts = df["success"].value_counts()
                fig_pie = px.pie(
                    values=success_counts.values,
                    names=["Success" if x else "Failure" for x in success_counts.index],
                    title="📊 Success vs Failure",
                    color_discrete_map={"Success": "#28a745", "Failure": "#dc3545"}
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # Success over time
                fig_success = px.bar(
                    df,
                    x=df.index,
                    y="success",
                    title="✅ Success/Failure Timeline",
                    labels={"success": "Success"},
                    color="success",
                    color_discrete_map={True: "#28a745", False: "#dc3545"}
                )
                st.plotly_chart(fig_success, use_container_width=True)
        
        # Tool usage statistics
        if "tool_calls" in df.columns:
            st.subheader("🔧 Tool Usage Statistics")
            
            total_tools = df["tool_calls"].sum()
            st.metric("Total Tool Calls", total_tools)
            
            # Add more tool statistics if available
        
        # Detailed data
        with st.expander("📋 View Detailed Data"):
            st.dataframe(df, use_container_width=True)
    
    else:
        st.info("No agent metrics available. Run `./venv/bin/python planning_agent.py` to generate metrics.")


def show_code_assistant(metrics):
    """Display code assistant metrics."""
    st.header("💻 Code Assistant Performance")
    
    if metrics["code_assistant_metrics"]:
        df = pd.DataFrame(metrics["code_assistant_metrics"])
        
        # Convert timestamp
        if "timestamp" in df.columns:
            df["timestamp"] = pd.to_datetime(df["timestamp"])
            df = df.sort_values("timestamp")
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_tasks = len(df)
            st.metric("Total Tasks", total_tasks)
        
        with col2:
            if "success" in df.columns:
                success_count = df["success"].sum()
                st.metric("Successful", success_count)
            else:
                st.metric("Successful", "N/A")
        
        with col3:
            if "attempts" in df.columns:
                avg_attempts = df["attempts"].mean()
                st.metric("Avg Attempts", f"{avg_attempts:.1f}")
            else:
                st.metric("Avg Attempts", "N/A")
        
        with col4:
            if "success" in df.columns:
                first_try_success = (df["attempts"] == 1).sum()
                st.metric("First-Try Success", first_try_success)
            else:
                st.metric("First-Try Success", "N/A")
        
        st.markdown("---")
        
        # Charts
        if "success" in df.columns and "attempts" in df.columns:
            col1, col2 = st.columns(2)
            
            with col1:
                # Success by attempt number
                attempt_success = df.groupby("attempts")["success"].mean().reset_index()
                fig_attempt = px.bar(
                    attempt_success,
                    x="attempts",
                    y="success",
                    title="📊 Success Rate by Attempt Number",
                    labels={"attempts": "Attempt Number", "success": "Success Rate"}
                )
                fig_attempt.update_yaxes(tickformat=".0%")
                st.plotly_chart(fig_attempt, use_container_width=True)
            
            with col2:
                # Self-healing effectiveness
                fig_healing = px.scatter(
                    df,
                    x=df.index,
                    y="attempts",
                    color="success",
                    title="🔧 Self-Healing Attempts",
                    labels={"attempts": "Number of Attempts"},
                    color_discrete_map={True: "#28a745", False: "#dc3545"}
                )
                st.plotly_chart(fig_healing, use_container_width=True)
        
        # Detailed data
        with st.expander("📋 View Detailed Data"):
            st.dataframe(df, use_container_width=True)
    
    else:
        st.info("No code assistant metrics available. Run `./venv/bin/python code_assistant.py` to generate metrics.")


if __name__ == "__main__":
    main()
