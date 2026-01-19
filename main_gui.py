"""
Arquivo: main_gui.py
Autor: Arildo Yank
Data: 18/01/2026
Descrição: Lançador da Interface Gráfica (Cockpit Pro) do FusionSim2.
           Carrega o Dashboard Avançado com telemetria completa e 3D.

Melhorias implementadas:
1. Sistema de logging avançado
2. Tratamento de erros robusto
3. Suporte a temas e estilos
4. Configuração de splash screen
5. Verificação de dependências
6. Sistema de argumentos de linha de comando
"""

import sys
import os
import argparse
import logging
from pathlib import Path
from datetime import datetime

from PyQt6.QtWidgets import QApplication, QSplashScreen
from PyQt6.QtGui import QPixmap, QFontDatabase, QIcon
from PyQt6.QtCore import Qt, QTimer

# Adiciona diretório atual ao path para garantir imports
sys.path.append(os.getcwd())


# Configura logging - CORRIGIDO: cria diretório primeiro
def setup_logging():
    """Setup logging with directory creation"""
    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    # Create log file path
    log_file = logs_dir / "fusionsim_gui.log"

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)


# Setup logging before using it
logger = setup_logging()


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='FusionSim2 PRO Cockpit')

    parser.add_argument('--theme', '-t', default='dark',
                        choices=['dark', 'light', 'fusion', 'hightech'],
                        help='Interface theme (default: dark)')

    parser.add_argument('--mode', '-m', default='full',
                        choices=['full', 'simulation', 'analysis', 'minimal'],
                        help='Startup mode (default: full)')

    parser.add_argument('--resolution', '-r', default='1920x1080',
                        help='Window resolution (default: 1920x1080)')

    parser.add_argument('--no-splash', action='store_true',
                        help='Disable splash screen')

    parser.add_argument('--debug', '-d', action='store_true',
                        help='Enable debug mode')

    parser.add_argument('--profile', '-p', default='default',
                        help='User profile to load')

    return parser.parse_args()


def check_dependencies():
    """Check if all required dependencies are available"""
    dependencies = {
        'PyQt6': True,  # Assumed since we're running
        'numpy': True,  # For calculations
        'matplotlib': True,  # For plotting
        'pyqtgraph': True,  # For real-time graphs
        'vpython': True,  # For 3D visualization (optional)
    }

    missing = []
    for dep, required in dependencies.items():
        if required:
            try:
                __import__(dep.replace('-', '_').lower())
            except ImportError:
                missing.append(dep)

    if missing:
        logger.warning(f"Missing optional dependencies: {', '.join(missing)}")
        logger.warning("Some features may be limited")

    return len(missing) == 0


def load_stylesheet(theme='dark'):
    """Load and apply Qt stylesheet based on theme"""
    styles_dir = Path("ui/styles")

    # Try to create styles directory if it doesn't exist
    styles_dir.mkdir(exist_ok=True)

    if theme == 'dark':
        style_file = styles_dir / "dark_theme.qss"
    elif theme == 'light':
        style_file = styles_dir / "light_theme.qss"
    elif theme == 'hightech':
        style_file = styles_dir / "hightech_theme.qss"
    else:
        style_file = styles_dir / "fusion_theme.qss"

    # Fallback to built-in styles if file doesn't exist
    if not style_file.exists():
        logger.warning(f"Stylesheet {style_file} not found, using built-in style")
        return create_builtin_style(theme)

    try:
        with open(style_file, 'r') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error loading stylesheet: {e}")
        return create_builtin_style(theme)


def create_builtin_style(theme):
    """Create a built-in style if external stylesheet fails"""
    if theme == 'dark':
        return """
        QMainWindow {
            background-color: #121212;
        }
        QWidget {
            color: #ffffff;
            background-color: #1e1e1e;
            font-family: 'Segoe UI', Arial, sans-serif;
        }
        QLabel {
            color: #ffffff;
        }
        QPushButton {
            background-color: #2a2a2a;
            border: 1px solid #555;
            padding: 8px 16px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #3a3a3a;
        }
        QPushButton:pressed {
            background-color: #1a1a1a;
        }
        QGroupBox {
            border: 2px solid #444;
            border-radius: 5px;
            margin-top: 10px;
            padding-top: 10px;
            font-weight: bold;
            color: #00aaff;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            background-color: #1e1e1e;
        }
        QTabWidget::pane {
            border: 1px solid #444;
            background-color: #1a1a1a;
        }
        QTabBar::tab {
            background-color: #2a2a2a;
            color: #aaa;
            padding: 8px 16px;
            margin-right: 2px;
        }
        QTabBar::tab:selected {
            background-color: #1a1a1a;
            color: #ffffff;
        }
        QTabBar::tab:hover {
            background-color: #3a3a3a;
        }
        """
    else:  # light theme
        return """
        QMainWindow {
            background-color: #f0f0f0;
        }
        QWidget {
            color: #000000;
            background-color: #ffffff;
            font-family: 'Segoe UI', Arial, sans-serif;
        }
        QLabel {
            color: #000000;
        }
        QPushButton {
            background-color: #e0e0e0;
            border: 1px solid #aaa;
            padding: 8px 16px;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #d0d0d0;
        }
        QPushButton:pressed {
            background-color: #c0c0c0;
        }
        QGroupBox {
            border: 2px solid #ccc;
            border-radius: 5px;
            margin-top: 10px;
            padding-top: 10px;
            font-weight: bold;
            color: #0066cc;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            background-color: #ffffff;
        }
        QTabWidget::pane {
            border: 1px solid #ccc;
            background-color: #f9f9f9;
        }
        QTabBar::tab {
            background-color: #e0e0e0;
            color: #555;
            padding: 8px 16px;
            margin-right: 2px;
        }
        QTabBar::tab:selected {
            background-color: #ffffff;
            color: #000000;
        }
        QTabBar::tab:hover {
            background-color: #d0d0d0;
        }
        """


def create_splash_screen():
    """Create and show splash screen"""
    # Try to load splash image
    splash_path = Path("ui/resources/splash.png")

    # Create resources directory if it doesn't exist
    splash_path.parent.mkdir(exist_ok=True)

    if splash_path.exists():
        pixmap = QPixmap(str(splash_path))
    else:
        # Create a simple splash screen if image not found
        from PyQt6.QtGui import QPainter, QColor, QFont
        from PyQt6.QtCore import QSize

        pixmap = QPixmap(600, 300)
        pixmap.fill(QColor(25, 35, 45))

        painter = QPainter(pixmap)
        painter.setPen(QColor(0, 200, 255))
        painter.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, "FusionSim2 PRO")

        painter.setPen(QColor(200, 200, 200))
        painter.setFont(QFont("Arial", 12))
        painter.drawText(0, 250, 600, 50,
                         Qt.AlignmentFlag.AlignCenter,
                         "Inicializando Sistema de Fusão...")
        painter.end()

    splash = QSplashScreen(pixmap)
    splash.show()

    # Add message to splash
    splash.showMessage("Carregando módulos...",
                       Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignCenter,
                       Qt.GlobalColor.white)

    return splash


def initialize_fonts():
    """Load custom fonts if available"""
    # Create fonts directory if it doesn't exist
    fonts_dir = Path("ui/resources/fonts")
    fonts_dir.mkdir(parents=True, exist_ok=True)

    font_paths = [
        "ui/resources/fonts/JetBrainsMono-Regular.ttf",
        "ui/resources/fonts/Roboto-Regular.ttf",
        "ui/resources/fonts/Orbitron-Regular.ttf",
    ]

    for font_path in font_paths:
        font_file = Path(font_path)
        if font_file.exists():
            try:
                font_id = QFontDatabase.addApplicationFont(font_path)
                if font_id != -1:
                    font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
                    logger.info(f"Loaded font: {font_family}")
            except Exception as e:
                logger.warning(f"Failed to load font {font_path}: {e}")
        else:
            logger.debug(f"Font file not found: {font_path}")


def main():
    """Main entry point for the FusionSim2 GUI"""
    print("\n" + "=" * 60)
    print("🖥️   FusionSim2 PRO - Cockpit de Controle Científico")
    print("=" * 60)

    # Parse command line arguments
    args = parse_arguments()

    # Set debug level
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Debug mode enabled")

    # Create application directory structure - MOVED EARLIER
    for directory in ['logs', 'config/profiles', 'data/sessions', 'ui/resources', 'ui/styles']:
        Path(directory).mkdir(parents=True, exist_ok=True)

    # Log startup information
    logger.info(f"Starting FusionSim2 PRO Cockpit")
    logger.info(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Python: {sys.version}")
    logger.info(f"Arguments: {vars(args)}")

    # Check dependencies
    logger.info("Checking dependencies...")
    check_dependencies()

    try:
        # Create the application
        app = QApplication(sys.argv)
        app.setApplicationName("FusionSim2 PRO")
        app.setOrganizationName("FusionResearchLab")
        app.setApplicationVersion("2.0.0")

        # Set application icon
        icon_path = Path("ui/resources/icon.png")
        if icon_path.exists():
            app.setWindowIcon(QIcon(str(icon_path)))
        else:
            # Create a simple icon file if it doesn't exist
            logger.debug("Icon file not found, using default")

        # Load fonts
        initialize_fonts()

        # Create splash screen
        splash = None
        if not args.no_splash:
            splash = create_splash_screen()
            app.processEvents()  # Allow splash to show immediately

        if splash:
            splash.showMessage("Carregando dashboard principal...",
                               Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignCenter,
                               Qt.GlobalColor.white)
            app.processEvents()

        # Import dashboard (delayed to show splash screen)
        try:
            from ui.dashboard import MainDashboard
            logger.info("Successfully imported MainDashboard")
        except ImportError as e:
            logger.error(f"Failed to import MainDashboard: {e}")

            # Try alternative import paths
            try:
                from ui.dashboard_enhanced import EnhancedMainDashboard as MainDashboard
                logger.info("Successfully imported EnhancedMainDashboard")
            except ImportError:
                logger.critical("Could not import any dashboard module. Exiting.")
                if splash:
                    splash.finish(None)
                sys.exit(1)

        # Create main window
        try:
            if splash:
                splash.showMessage("Inicializando cockpit...",
                                   Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignCenter,
                                   Qt.GlobalColor.white)
                app.processEvents()

            # Pass arguments to dashboard if it accepts them
            try:
                window = MainDashboard(
                    theme=args.theme,
                    startup_mode=args.mode,
                    profile=args.profile
                )
            except TypeError:
                # Dashboard doesn't accept arguments, create without them
                logger.debug("Dashboard doesn't accept initialization arguments")
                window = MainDashboard()

            logger.info("MainDashboard created successfully")

            # Apply stylesheet
            stylesheet = load_stylesheet(args.theme)
            app.setStyleSheet(stylesheet)
            logger.info(f"Applied {args.theme} theme")

            # Set window size based on resolution argument
            if args.resolution:
                try:
                    width, height = map(int, args.resolution.lower().split('x'))
                    window.resize(width, height)
                    logger.info(f"Set window resolution to {width}x{height}")
                except:
                    # Default to 80% of screen size
                    screen = app.primaryScreen().availableGeometry()
                    window.resize(int(screen.width() * 0.8), int(screen.height() * 0.8))
                    logger.info(
                        f"Set window to 80% of screen: {int(screen.width() * 0.8)}x{int(screen.height() * 0.8)}")

            # Center window
            screen_geometry = app.primaryScreen().availableGeometry()
            x = (screen_geometry.width() - window.width()) // 2
            y = (screen_geometry.height() - window.height()) // 2
            window.move(x, y)

            # Final splash message and show window
            if splash:
                splash.showMessage("Pronto!",
                                   Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignCenter,
                                   Qt.GlobalColor.green)
                app.processEvents()
                QTimer.singleShot(500, lambda: show_main_window(window, splash))
            else:
                window.show()
                logger.info("Main window displayed")

            # Log successful startup
            logger.info("FusionSim2 PRO started successfully")

            # Return code
            return_code = app.exec()

            # Clean shutdown
            logger.info("Shutting down FusionSim2 PRO")
            return return_code

        except Exception as e:
            logger.critical(f"Failed to initialize main window: {e}", exc_info=True)
            if splash:
                splash.finish(None)

            # Show error dialog
            from PyQt6.QtWidgets import QMessageBox
            error_dialog = QMessageBox()
            error_dialog.setIcon(QMessageBox.Icon.Critical)
            error_dialog.setWindowTitle("Erro de Inicialização")
            error_dialog.setText(f"Falha ao iniciar o FusionSim2 PRO:")
            error_dialog.setInformativeText(str(e))
            error_dialog.setDetailedText(format_exception_details())
            error_dialog.exec()

            return 1

    except Exception as e:
        logger.critical(f"Critical error during startup: {e}", exc_info=True)
        return 1


def show_main_window(window, splash):
    """Show main window and close splash screen"""
    window.show()
    window.raise_()  # Bring to front
    window.activateWindow()  # Focus
    splash.finish(window)


def format_exception_details():
    """Format exception details for display"""
    import traceback
    exc_info = traceback.format_exc()

    # Add system information
    system_info = f"""
    Python: {sys.version}
    Platform: {sys.platform}
    Executable: {sys.executable}
    Current Directory: {os.getcwd()}
    """

    return f"Exception Details:\n{exc_info}\n\nSystem Information:\n{system_info}"


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido pelo usuário.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Erro não tratado: {e}")
        # Try to log if logging is set up
        try:
            logging.exception("Unhandled exception")
        except:
            pass  # Ignore if logging fails
        sys.exit(1)