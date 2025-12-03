# cli_interface.py
import argparse
import sys
from system_analyzer_plugin import SystemAnalyzerPlugin

def main():
    parser = argparse.ArgumentParser(description="Analizador de Sistemas Operativos")
    parser.add_argument('--report', '-r', choices=['text', 'json', 'html'], 
                       default='text', help='Formato del reporte')
    parser.add_argument('--specs', '-s', action='store_true', 
                       help='Mostrar solo especificaciones')
    parser.add_argument('--architecture', '-a', action='store_true', 
                       help='Mostrar solo arquitectura')
    parser.add_argument('--recommendations', '-rec', action='store_true', 
                       help='Mostrar solo recomendaciones')
    
    args = parser.parse_args()
    
    analyzer = SystemAnalyzerPlugin()
    
    print(f"Iniciando {analyzer.name} v{analyzer.version}")
    print("=" * 50)
    
    if args.architecture:
        arch = analyzer.get_os_architecture()
        print("ARQUITECTURA DEL SISTEMA:")
        for key, value in arch.items():
            print(f"  {key}: {value}")
            
    elif args.specs:
        specs = analyzer.get_os_specifications()
        print("ESPECIFICACIONES DEL SO:")
        for key, value in specs.items():
            if key != "architecture":
                print(f"  {key}: {value}")
                
    elif args.recommendations:
        recs = analyzer.get_system_recommendations()
        print("RECOMENDACIONES:")
        for category, items in recs.items():
            if items:
                print(f"\n{category.upper().replace('_', ' ')}:")
                for item in items:
                    print(f"  • {item}")
                    
    else:
        report = analyzer.generate_report(args.report)
        print(report)

if __name__ == "__main__":
    main()