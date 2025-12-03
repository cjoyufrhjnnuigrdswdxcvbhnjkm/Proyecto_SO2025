# system_analyzer_plugin.py - VERSIÓN CORREGIDA
import platform
import psutil
import socket
import os
import subprocess
from typing import Dict, List, Tuple
import json

class SystemAnalyzerPlugin:
    def __init__(self):
        self.name = "System Analyzer OS Plugin"
        self.version = "1.0.0"
        self.description = "Analizador completo de especificaciones y arquitectura de sistemas operativos"
        self._specs_cache = None  # Cache para evitar recursión
        
    def get_plugin_info(self) -> Dict:
        """Información del plugin"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description
        }
    
    def detect_os_family(self) -> str:
        """Detecta la familia del sistema operativo"""
        system = platform.system().lower()
        
        if system == "windows":
            return "Windows"
        elif system == "linux":
            return "Linux"
        elif system == "darwin":
            return "macOS"
        elif system == "android":
            return "Android"
        else:
            return "Unknown"
    
    def get_os_architecture(self) -> Dict:
        """Define y analiza la arquitectura del sistema operativo"""
        arch_info = {}
        
        # Arquitectura de la máquina
        machine_arch = platform.machine().lower()
        arch_info["machine_architecture"] = machine_arch
        
        # Arquitectura del sistema
        system_arch = platform.architecture()[0]
        arch_info["system_architecture"] = system_arch
        
        # Procesador
        arch_info["processor"] = platform.processor()
        
        # Determinar tipo de arquitectura
        if '64' in system_arch:
            arch_info["architecture_type"] = "64-bit"
        elif '32' in system_arch:
            arch_info["architecture_type"] = "32-bit"
        else:
            arch_info["architecture_type"] = "Unknown"
            
        # Detectar si es ARM o x86
        if 'arm' in machine_arch or 'aarch' in machine_arch:
            arch_info["cpu_family"] = "ARM"
        elif 'x86' in machine_arch or 'amd64' in machine_arch:
            arch_info["cpu_family"] = "x86/x64"
        else:
            arch_info["cpu_family"] = "Other"
            
        return arch_info
    
    def get_os_specifications(self) -> Dict:
        """Obtiene especificaciones detalladas del sistema operativo"""
        specs = {}
        
        # Información básica del SO
        specs["os_family"] = self.detect_os_family()
        specs["os_name"] = platform.system()
        specs["os_version"] = platform.version()
        specs["os_release"] = platform.release()
        specs["platform"] = platform.platform()
        
        # Información específica por sistema operativo
        if specs["os_family"] == "Windows":
            specs.update(self._get_windows_specs())
        elif specs["os_family"] == "Linux":
            specs.update(self._get_linux_specs())
        elif specs["os_family"] == "macOS":
            specs.update(self._get_macos_specs())
        
        # Arquitectura
        specs["architecture"] = self.get_os_architecture()
        
        return specs
    
    def _get_windows_specs(self) -> Dict:
        """Especificaciones específicas para Windows"""
        win_specs = {}
        try:
            # Obtener edición de Windows
            result = subprocess.run(
                ['wmic', 'os', 'get', 'Caption,Version,OSArchitecture', '/value'], 
                capture_output=True, text=True
            )
            for line in result.stdout.split('\n'):
                if 'Caption' in line:
                    win_specs["windows_edition"] = line.split('=')[1].strip()
                elif 'OSArchitecture' in line:
                    win_specs["windows_architecture"] = line.split('=')[1].strip()
                    
            # Información de build
            win_specs["build_number"] = platform.version()
            
        except Exception as e:
            win_specs["windows_info_error"] = str(e)
            
        return win_specs
    
    def _get_linux_specs(self) -> Dict:
        """Especificaciones específicas para Linux"""
        linux_specs = {}
        try:
            # Detectar distribución
            if os.path.exists('/etc/os-release'):
                with open('/etc/os-release', 'r') as f:
                    for line in f:
                        if line.startswith('PRETTY_NAME='):
                            linux_specs["distribution"] = line.split('=')[1].strip().strip('"')
                        elif line.startswith('ID='):
                            linux_specs["distro_id"] = line.split('=')[1].strip().strip('"')
            
            # Kernel version
            linux_specs["kernel_version"] = platform.release()
            
            # Desktop Environment
            desktop = os.environ.get('XDG_CURRENT_DESKTOP', 'Unknown')
            linux_specs["desktop_environment"] = desktop
            
        except Exception as e:
            linux_specs["linux_info_error"] = str(e)
            
        return linux_specs
    
    def _get_macos_specs(self) -> Dict:
        """Especificaciones específicas para macOS"""
        mac_specs = {}
        try:
            # Versión de macOS
            result = subprocess.run(
                ['sw_vers'], capture_output=True, text=True
            )
            for line in result.stdout.split('\n'):
                if 'ProductName' in line:
                    mac_specs["macos_name"] = line.split(':')[1].strip()
                elif 'ProductVersion' in line:
                    mac_specs["macos_version"] = line.split(':')[1].strip()
                elif 'BuildVersion' in line:
                    mac_specs["macos_build"] = line.split(':')[1].strip()
                    
        except Exception as e:
            mac_specs["macos_info_error"] = str(e)
            
        return mac_specs
    
    def get_hardware_specs(self) -> Dict:
        """Obtiene especificaciones de hardware"""
        hardware = {}
        
        try:
            # CPU
            hardware["cpu_cores_physical"] = psutil.cpu_count(logical=False)
            hardware["cpu_cores_logical"] = psutil.cpu_count(logical=True)
            cpu_freq = psutil.cpu_freq()
            hardware["cpu_frequency"] = cpu_freq._asdict() if cpu_freq else None
            
            # Memoria
            memory = psutil.virtual_memory()
            hardware["memory_total_gb"] = round(memory.total / (1024**3), 2)
            hardware["memory_available_gb"] = round(memory.available / (1024**3), 2)
            hardware["memory_used_percent"] = memory.percent
            
            # Disco
            disk = psutil.disk_usage('/')
            hardware["disk_total_gb"] = round(disk.total / (1024**3), 2)
            hardware["disk_used_gb"] = round(disk.used / (1024**3), 2)
            hardware["disk_free_gb"] = round(disk.free / (1024**3), 2)
            hardware["disk_used_percent"] = disk.percent
            
            # Información de red
            hostname = socket.gethostname()
            hardware["hostname"] = hostname
            try:
                hardware["ip_address"] = socket.gethostbyname(hostname)
            except:
                hardware["ip_address"] = "No disponible"
                
        except Exception as e:
            hardware["hardware_info_error"] = str(e)
            
        return hardware
    
    def get_system_recommendations(self) -> Dict:
        """Proporciona recomendaciones basadas en el análisis del sistema"""
        # Usar cache para evitar recursión
        if self._specs_cache is None:
            self._specs_cache = self._get_basic_specs()
            
        specs = self._specs_cache
        recommendations = {
            "compatibility_issues": [],
            "performance_recommendations": [],
            "security_notes": [],
            "general_notes": []
        }
        
        # Verificar arquitectura
        arch_type = specs["architecture"]["architecture_type"]
        if arch_type == "32-bit":
            recommendations["compatibility_issues"].append(
                "Sistema 32-bit detectado. Puede tener limitaciones con software moderno."
            )
        
        # Verificar memoria
        memory_gb = specs["hardware"]["memory_total_gb"]
        os_family = specs["os_specifications"]["os_family"]
        
        if memory_gb < 4:
            recommendations["performance_recommendations"].append(
                f"Memoria RAM baja ({memory_gb} GB). Considere actualizar a al menos 8 GB."
            )
        elif memory_gb < 8:
            recommendations["performance_recommendations"].append(
                f"Memoria RAM moderada ({memory_gb} GB). Adecuada para tareas básicas."
            )
        
        # Recomendaciones específicas por SO
        if os_family == "Windows":
            if "Windows 7" in str(specs["os_specifications"].get("windows_edition", "")):
                recommendations["security_notes"].append(
                    "Windows 7 detectado - Sistema operativo sin soporte oficial. Considere actualizar."
                )
        
        return recommendations
    
    def _get_basic_specs(self) -> Dict:
        """Obtiene especificaciones básicas sin recursión"""
        return {
            "os_specifications": self.get_os_specifications(),
            "hardware": self.get_hardware_specs()
        }
    
    def get_os_specs_complete(self) -> Dict:
        """Obtiene un análisis completo del sistema"""
        # Usar cache para evitar llamadas recursivas
        if self._specs_cache is None:
            self._specs_cache = self._get_basic_specs()
            
        return {
            "plugin_info": self.get_plugin_info(),
            "os_specifications": self._specs_cache["os_specifications"],
            "hardware": self._specs_cache["hardware"],
            "recommendations": self.get_system_recommendations(),
            "timestamp": platform.uname()._asdict()
        }
    
    def generate_report(self, format_type: str = "text") -> str:
        """Genera un reporte en diferentes formatos"""
        complete_analysis = self.get_os_specs_complete()
        
        if format_type == "json":
            return json.dumps(complete_analysis, indent=2, ensure_ascii=False)
        elif format_type == "html":
            return self._generate_html_report(complete_analysis)
        else:
            return self._generate_text_report(complete_analysis)
    
    def _generate_text_report(self, analysis: Dict) -> str:
        """Genera reporte en texto plano"""
        report = []
        report.append("=" * 60)
        report.append("ANÁLISIS COMPLETO DEL SISTEMA OPERATIVO")
        report.append("=" * 60)
        
        # Información del SO
        os_specs = analysis["os_specifications"]
        report.append(f"\nSISTEMA OPERATIVO:")
        report.append(f"  Familia: {os_specs['os_family']}")
        report.append(f"  Nombre: {os_specs['os_name']}")
        report.append(f"  Versión: {os_specs['os_version']}")
        report.append(f"  Release: {os_specs['os_release']}")
        
        # Arquitectura
        arch = analysis["os_specifications"]["architecture"]
        report.append(f"\nARQUITECTURA:")
        report.append(f"  Tipo: {arch['architecture_type']}")
        report.append(f"  Familia CPU: {arch['cpu_family']}")
        report.append(f"  Arquitectura máquina: {arch['machine_architecture']}")
        
        # Hardware
        hw = analysis["hardware"]
        report.append(f"\nHARDWARE:")
        report.append(f"  CPU Cores (Físicos/Lógicos): {hw['cpu_cores_physical']}/{hw['cpu_cores_logical']}")
        report.append(f"  Memoria RAM: {hw['memory_total_gb']} GB")
        report.append(f"  Almacenamiento: {hw['disk_total_gb']} GB")
        report.append(f"  Hostname: {hw['hostname']}")
        report.append(f"  IP: {hw['ip_address']}")
        
        # Recomendaciones
        recs = analysis["recommendations"]
        report.append(f"\nRECOMENDACIONES:")
        for category, items in recs.items():
            if items:
                report.append(f"  {category.replace('_', ' ').title()}:")
                for item in items:
                    report.append(f"    - {item}")
        
        return "\n".join(report)
    
    def _generate_html_report(self, analysis: Dict) -> str:
        """Genera reporte en formato HTML"""
        html = f"""
        <html>
        <head>
            <title>Análisis del Sistema - {analysis['os_specifications']['os_family']}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .section {{ margin-bottom: 20px; padding: 15px; border: 1px solid #ddd; }}
                .warning {{ color: orange; font-weight: bold; }}
                .info {{ color: blue; }}
            </style>
        </head>
        <body>
            <h1>Análisis del Sistema Operativo</h1>
            <div class="section">
                <h2>Sistema Operativo: {analysis['os_specifications']['os_family']}</h2>
                <p><strong>Arquitectura:</strong> {analysis['os_specifications']['architecture']['architecture_type']}</p>
                <p><strong>Memoria RAM:</strong> {analysis['hardware']['memory_total_gb']} GB</p>
            </div>
        </body>
        </html>
        """
        return html