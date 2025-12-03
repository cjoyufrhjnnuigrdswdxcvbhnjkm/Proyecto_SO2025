# examples.py
from system_analyzer_plugin import SystemAnalyzerPlugin
    
# Uso básico
analyzer = SystemAnalyzerPlugin()

# 1. Obtener información completa
completo = analyzer.get_os_specs_complete()
print("Análisis completo del sistema:")

# 2. Solo arquitectura
arquitectura = analyzer.get_os_architecture()
print(f"Arquitectura: {arquitectura['architecture_type']}")
print(f"Familia CPU: {arquitectura['cpu_family']}")

# 3. Reporte en JSON
reporte_json = analyzer.generate_report('json')
print(reporte_json)

# 4. Recomendaciones específicas
recomendaciones = analyzer.get_system_recommendations()
for categoria, items in recomendaciones.items():
    if items:
        print(f"\n{categoria}:")
        for item in items:
            print(f"  - {item}")