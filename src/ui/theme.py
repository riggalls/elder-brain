"""Custom Gradio theme definitions for the Elder Brain UI."""

import gradio as gr


class ElderBrainTheme(gr.themes.Soft):
    """
    Custom theme that currently mirrors Gradio's built-in Soft theme.

    Defining our own theme class allows future color tweaks to be centralized
    without changing the UI construction code. By inheriting from
    ``gr.themes.Soft``, we keep the existing appearance unchanged.
    """

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

