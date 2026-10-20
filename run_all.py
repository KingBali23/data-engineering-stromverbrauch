"""Aufruf aus beliebigem Arbeitsverzeichnis: python run_all.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
import pipeline
import analysis
pipeline.run()
analysis.run()
