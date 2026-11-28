"""Shared presentation primitives for consistent, responsive information cards."""

import html

import streamlit as st


def escaped(value):
    return html.escape(str(value))


def heading(title, subtitle):
    st.markdown(
        f'<h1>{escaped(title)}</h1><p class="subtitle">{escaped(subtitle)}</p>',
        unsafe_allow_html=True,
    )


def cards(items, columns=3):
    """Equal tracks/height per row; content flows naturally at narrow widths."""
    markup = f'<div class="vg-grid vg-cols-{columns}">'
    for label, value, note in items:
        markup += (
            f'<section class="vg-card"><div class="card-label">{escaped(label)}</div>'
            f'<div class="card-value" dir="auto">{escaped(value)}</div>'
            f'<p class="card-note" dir="auto">{escaped(note)}</p></section>'
        )
    st.markdown(markup + "</div>", unsafe_allow_html=True)


def steps(current):
    labels = ["Your stay", "Confirm date", "Optional reminders"]
    markup = '<div class="vg-steps" aria-label="Setup progress">'
    for i, label in enumerate(labels):
        markup += f'<span class="{"current" if i == current else ""}">{i + 1}. {label}</span>'
    st.markdown(markup + "</div>", unsafe_allow_html=True)
