@echo off
echo ============================================================
echo           Elder Brain Test Suite
echo ============================================================
echo.

echo Running System Info Tests...
py -m unittest tests.test_system_info -v
echo.

echo Running Model Info Tests...
py -m unittest tests.test_model_info -v
echo.

echo Running Ollama Helper Tests...
py -m unittest tests.test_ollama_helper -v
echo.

echo Running Tournament Manager Tests...
py -m unittest tests.test_tournament_manager -v
echo.

echo Running UI/Gradio Interface Tests...
py -m unittest tests.test_gradio_interface -v
echo.

echo ============================================================
echo                    TESTS COMPLETE
echo ============================================================




