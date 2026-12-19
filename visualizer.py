"""
EduTracker - CSV-Based Data Visualization Module.
Generates 8 professional charts using Pandas, Matplotlib, and Seaborn.
Reads actual records directly from CSV files in the data/ directory:
1. Student CGPA Bar Chart
2. Department-wise Student Distribution
3. CGPA Comparison Chart (Distribution & Tiers)
4. Semester-wise SGPA Comparison (Line Graph)
5. Skills Distribution Chart
6. Projects Status Chart
7. Achievement Category Chart
8. Top-Performing Students Chart
Theme: Navy Blue, Teal, and Clean White.
"""

import io
import base64
import os
import pandas as pd
import numpy as np

import matplotlib
matplotlib.use('Agg')  # Headless backend for web servers
import matplotlib.pyplot as plt
import seaborn as sns

import csv_manager as cm

# Color Palette: Navy Blue, Teal, White, Light Grey
COLOR_NAVY = "#1e3a8a"
COLOR_TEAL = "#0d9488"
COLOR_TEAL_LIGHT = "#14b8a6"
COLOR_DARK_SLATE = "#0f172a"
COLOR_ACCENT = "#0284c7"
COLOR_CORAL = "#f43f5e"
COLOR_AMBER = "#f59e0b"
COLOR_GREEN = "#10b981"

PALETTE = [COLOR_NAVY, COLOR_TEAL, COLOR_ACCENT, COLOR_TEAL_LIGHT, COLOR_AMBER, COLOR_GREEN, COLOR_CORAL]


def _fig_to_base64_and_bytes(fig):
    """Save matplotlib figure to PNG bytes and base64 string, then close figure."""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=120, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    buf.seek(0)
    raw_bytes = buf.getvalue()
    b64_str = base64.b64encode(raw_bytes).decode('utf-8')
    return raw_bytes, f"data:image/png;base64,{b64_str}"


def _get_students_df():
    """Load students from CSV."""
    if os.path.exists(cm.STUDENTS_FILE):
        df = pd.read_csv(cm.STUDENTS_FILE)
        df['cgpa'] = pd.to_numeric(df['cgpa'], errors='coerce').fillna(0.0)
        return df
    return pd.DataFrame()


def _get_academics_df():
    """Load academics from CSV."""
    if os.path.exists(cm.ACADEMICS_FILE):
        df = pd.read_csv(cm.ACADEMICS_FILE)
        df['sgpa'] = pd.to_numeric(df['sgpa'], errors='coerce').fillna(0.0)
        df['semester'] = pd.to_numeric(df['semester'], errors='coerce').fillna(1).astype(int)
        df['attendance'] = pd.to_numeric(df['attendance'], errors='coerce').fillna(0.0)
        return df
    return pd.DataFrame()


# 1. Student CGPA Bar Chart
def generate_cgpa_bar_chart():
    df = _get_students_df()
    if df.empty:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.text(0.5, 0.5, "No Student Data in CSV", ha='center', va='center', color='gray')
        return _fig_to_base64_and_bytes(fig)

    sorted_df = df.sort_values(by='cgpa', ascending=False)
    fig, ax = plt.subplots(figsize=(10, 5))
    sns.set_theme(style="whitegrid", font="sans-serif")

    norm = plt.Normalize(sorted_df['cgpa'].min() - 0.5, sorted_df['cgpa'].max())
    colors = plt.cm.GnBu(norm(sorted_df['cgpa']))

    labels = [f"{r['name']}\n({r['roll_number']})" for _, r in sorted_df.iterrows()]
    bars = ax.bar(labels, sorted_df['cgpa'], color=colors, edgecolor=COLOR_NAVY, linewidth=1.2, width=0.6)

    avg_cgpa = sorted_df['cgpa'].mean()
    ax.axhline(avg_cgpa, color='#dc2626', linestyle='--', linewidth=1.8, label=f"Batch Avg CGPA: {avg_cgpa:.2f}")

    for bar in bars:
        h = bar.get_height()
        ax.annotate(f"{h:.2f}", xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 4), textcoords="offset points", ha='center', va='bottom',
                    fontsize=8.5, fontweight='bold', color=COLOR_DARK_SLATE)

    ax.set_title("Student CGPA Comparison (from students.csv)", fontsize=14, fontweight='bold', color=COLOR_NAVY, pad=12)
    ax.set_xlabel("Student Name & Roll Number", fontsize=10, fontweight='bold', color='#475569', labelpad=8)
    ax.set_ylabel("CGPA (Scale of 10)", fontsize=10, fontweight='bold', color='#475569', labelpad=8)
    ax.set_ylim(0, 11)
    ax.tick_params(axis='x', rotation=35, labelsize=8)
    ax.legend(loc='upper right', frameon=True, facecolor='white')
    plt.tight_layout()
    return _fig_to_base64_and_bytes(fig)


# 2. Department-wise Student Distribution
def generate_dept_distribution_chart():
    df = _get_students_df()
    if df.empty:
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.text(0.5, 0.5, "No Department Data", ha='center', va='center')
        return _fig_to_base64_and_bytes(fig)

    dept_counts = df['department'].value_counts()
    fig, ax = plt.subplots(figsize=(6.5, 6))

    colors = [COLOR_NAVY, COLOR_TEAL, COLOR_ACCENT, COLOR_TEAL_LIGHT, COLOR_AMBER, COLOR_GREEN][:len(dept_counts)]
    wedges, texts, autotexts = ax.pie(
        dept_counts.values,
        labels=dept_counts.index,
        autopct='%1.1f%%',
        colors=colors,
        startangle=140,
        pctdistance=0.75,
        wedgeprops=dict(width=0.45, edgecolor='white', linewidth=2)
    )

    for at in autotexts:
        at.set_color('white')
        at.set_fontweight('bold')
        at.set_fontsize(9.5)
    for t in texts:
        t.set_fontweight('600')
        t.set_color(COLOR_DARK_SLATE)

    ax.text(0, 0, f"{len(df)}\nStudents", ha='center', va='center', fontsize=12, fontweight='bold', color=COLOR_NAVY)
    ax.set_title("Department-wise Student Distribution", fontsize=14, fontweight='bold', color=COLOR_NAVY, pad=12)
    plt.tight_layout()
    return _fig_to_base64_and_bytes(fig)


# 3. CGPA Comparison Chart (KDE Distribution & Tiers)
def generate_cgpa_comparison_chart():
    df = _get_students_df()
    if df.empty:
        fig, ax = plt.subplots(figsize=(8, 4.5))
        ax.text(0.5, 0.5, "No CGPA Data", ha='center', va='center')
        return _fig_to_base64_and_bytes(fig)

    fig, ax = plt.subplots(figsize=(9, 4.8))
    sns.set_theme(style="whitegrid")

    sns.histplot(df['cgpa'], kde=True, bins=6, color=COLOR_TEAL, edgecolor='white', linewidth=1.5, ax=ax)
    mean_val = df['cgpa'].mean()
    median_val = df['cgpa'].median()

    ax.axvline(mean_val, color=COLOR_NAVY, linestyle='--', linewidth=2, label=f"Mean: {mean_val:.2f}")
    ax.axvline(median_val, color=COLOR_CORAL, linestyle=':', linewidth=2, label=f"Median: {median_val:.2f}")

    ax.set_title("CGPA Distribution & Density Comparison", fontsize=14, fontweight='bold', color=COLOR_NAVY, pad=12)
    ax.set_xlabel("CGPA Score Range", fontsize=10, fontweight='bold', color='#475569')
    ax.set_ylabel("Student Count", fontsize=10, fontweight='bold', color='#475569')
    ax.legend(loc='upper left', frameon=True, facecolor='white')
    plt.tight_layout()
    return _fig_to_base64_and_bytes(fig)


# 4. Semester-wise SGPA Comparison (Line Graph)
def generate_semester_sgpa_trend():
    df = _get_academics_df()
    fig, ax = plt.subplots(figsize=(9, 4.8))
    sns.set_theme(style="whitegrid")

    if df.empty:
        ax.text(0.5, 0.5, "No Academic Records in CSV", ha='center', va='center')
        return _fig_to_base64_and_bytes(fig)

    sem_summary = df.groupby('semester')['sgpa'].agg(['mean', 'max', 'min']).reset_index()

    ax.plot(sem_summary['semester'], sem_summary['mean'], marker='o', markersize=8, color=COLOR_NAVY,
            linewidth=2.8, label='Average SGPA', zorder=4)
    ax.plot(sem_summary['semester'], sem_summary['max'], marker='^', markersize=6, color=COLOR_TEAL,
            linestyle=':', linewidth=1.8, label='Highest SGPA')
    ax.plot(sem_summary['semester'], sem_summary['min'], marker='v', markersize=6, color=COLOR_AMBER,
            linestyle=':', linewidth=1.8, label='Lowest SGPA')

    ax.fill_between(sem_summary['semester'], sem_summary['mean'], color=COLOR_TEAL, alpha=0.15)

    for _, r in sem_summary.iterrows():
        ax.annotate(f"{r['mean']:.2f}", xy=(r['semester'], r['mean']), xytext=(0, 8),
                    textcoords="offset points", ha='center', va='bottom', fontsize=9, fontweight='bold', color=COLOR_NAVY)

    ax.set_title("Semester-wise SGPA Comparison & Trend (academics.csv)", fontsize=14, fontweight='bold', color=COLOR_NAVY, pad=12)
    ax.set_xlabel("Semester", fontsize=10, fontweight='bold', color='#475569')
    ax.set_ylabel("SGPA", fontsize=10, fontweight='bold', color='#475569')
    ax.set_xticks(sem_summary['semester'])
    ax.set_xticklabels([f"Sem {int(s)}" for s in sem_summary['semester']])
    ax.set_ylim(6.0, 10.2)
    ax.legend(loc='lower right', frameon=True, facecolor='white')
    plt.tight_layout()
    return _fig_to_base64_and_bytes(fig)


# 5. Skills Distribution Chart
def generate_skills_distribution_chart():
    skills = cm._read_csv(cm.SKILLS_FILE) if os.path.exists(cm.SKILLS_FILE) else []
    fig, ax = plt.subplots(figsize=(9, 4.8))
    sns.set_theme(style="whitegrid")

    if not skills:
        ax.text(0.5, 0.5, "No Skills in CSV", ha='center', va='center')
        return _fig_to_base64_and_bytes(fig)

    df = pd.DataFrame(skills)
    skill_counts = df['skill_name'].value_counts()

    bars = ax.bar(skill_counts.index, skill_counts.values, color=COLOR_TEAL, edgecolor=COLOR_NAVY, linewidth=1.2, width=0.55)
    for bar in bars:
        h = bar.get_height()
        ax.annotate(f"{int(h)}", xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 3), textcoords="offset points", ha='center', va='bottom',
                    fontsize=9, fontweight='bold', color=COLOR_DARK_SLATE)

    ax.set_title("Skills Distribution Across Students (skills.csv)", fontsize=14, fontweight='bold', color=COLOR_NAVY, pad=12)
    ax.set_xlabel("Technical Skill", fontsize=10, fontweight='bold', color='#475569')
    ax.set_ylabel("Student Count", fontsize=10, fontweight='bold', color='#475569')
    ax.tick_params(axis='x', rotation=25, labelsize=9)
    plt.tight_layout()
    return _fig_to_base64_and_bytes(fig)


# 6. Projects Status Chart
def generate_projects_status_chart():
    projects = cm._read_csv(cm.PROJECTS_FILE) if os.path.exists(cm.PROJECTS_FILE) else []
    fig, ax = plt.subplots(figsize=(6.5, 5))

    if not projects:
        ax.text(0.5, 0.5, "No Projects Data", ha='center', va='center')
        return _fig_to_base64_and_bytes(fig)

    df = pd.DataFrame(projects)
    status_counts = df['status'].value_counts()

    colors = [COLOR_GREEN, COLOR_AMBER, COLOR_CORAL][:len(status_counts)]
    ax.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%', colors=colors, startangle=140,
           wedgeprops=dict(edgecolor='white', linewidth=2))

    ax.set_title("Projects Status Breakdown (projects.csv)", fontsize=14, fontweight='bold', color=COLOR_NAVY, pad=12)
    plt.tight_layout()
    return _fig_to_base64_and_bytes(fig)


# 7. Achievement Category Chart
def generate_achievement_category_chart():
    achievements = cm._read_csv(cm.ACHIEVEMENTS_FILE) if os.path.exists(cm.ACHIEVEMENTS_FILE) else []
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    sns.set_theme(style="whitegrid")

    if not achievements:
        ax.text(0.5, 0.5, "No Achievements in CSV", ha='center', va='center')
        return _fig_to_base64_and_bytes(fig)

    df = pd.DataFrame(achievements)
    cat_counts = df['category'].value_counts()

    bars = ax.barh(cat_counts.index, cat_counts.values, color=COLOR_NAVY, edgecolor=COLOR_TEAL, height=0.55)
    for bar in bars:
        w = bar.get_width()
        ax.text(w + 0.05, bar.get_y() + bar.get_height()/2, f"{int(w)}",
                va='center', fontsize=9.5, fontweight='bold', color=COLOR_DARK_SLATE)

    ax.set_title("Achievements by Category (achievements.csv)", fontsize=14, fontweight='bold', color=COLOR_NAVY, pad=12)
    ax.set_xlabel("Number of Achievements", fontsize=10, fontweight='bold', color='#475569')
    ax.set_ylabel("Category", fontsize=10, fontweight='bold', color='#475569')
    plt.tight_layout()
    return _fig_to_base64_and_bytes(fig)


# 8. Top-Performing Students Chart
def generate_top_performers_chart():
    df = _get_students_df()
    fig, ax = plt.subplots(figsize=(9, 4.8))
    sns.set_theme(style="whitegrid")

    if df.empty:
        ax.text(0.5, 0.5, "No Student Data", ha='center', va='center')
        return _fig_to_base64_and_bytes(fig)

    top5 = df.nlargest(5, 'cgpa').sort_values(by='cgpa', ascending=True)
    colors = ['#5eead4', '#2dd4bf', '#14b8a6', '#0d9488', '#0f766e'][-len(top5):]

    labels = [f"#{len(top5) - i}. {r['name']} ({r['roll_number']}) - {r['department']}" for i, (_, r) in enumerate(top5.iterrows())]
    bars = ax.barh(labels, top5['cgpa'], color=colors, edgecolor=COLOR_NAVY, linewidth=1.2, height=0.55)

    for bar, (_, r) in zip(bars, top5.iterrows()):
        w = bar.get_width()
        ax.text(w - 0.4, bar.get_y() + bar.get_height()/2, f"{w:.2f}",
                ha='right', va='center', color='white', fontweight='bold', fontsize=10)

    ax.set_title("Top 5 Performing Students by CGPA (students.csv)", fontsize=14, fontweight='bold', color=COLOR_NAVY, pad=12)
    ax.set_xlabel("CGPA Achieved", fontsize=10, fontweight='bold', color='#475569')
    ax.set_xlim(0, 10.5)
    plt.tight_layout()
    return _fig_to_base64_and_bytes(fig)
