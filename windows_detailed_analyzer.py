# windows_detailed_analyzer.py - ANALIZADOR DETALLADO PARA WINDOWS
import platform
import psutil
import socket
import os
import subprocess
import winreg
import wmi
from typing import Dict, List
import json
from datetime import datetime

class WindowsDetailedAnalyzer:
    def __init__(self):
        self.name = "Windows Detailed Analyzer"
        self.version = "2.0.0"
        self.description = "Analizador detallado de especificaciones para Windows"
        
    def get_system_summary(self) -> Dict:
        """Resumen completo del sistema"""
        return {
            "analysis_timestamp": datetime.now().isoformat(),
            "system_info": self.get_windows_system_info(),
            "hardware_detailed": self.get_detailed_hardware(),
            "network_info": self.get_network_info(),
            "storage_info": self.get_storage_details(),
            "performance_metrics": self.get_performance_metrics(),
            "windows_features": self.get_windows_features(),
            "security_status": self.get_security_status()
        }
    
    def get_windows_system_info(self) -> Dict:
        """Información detallada de Windows"""
        win_info = {}
        
        try:
            # Información básica del sistema
            win_info["computer_name"] = platform.node()
            win_info["windows_edition"] = self._get_windows_edition()
            win_info["windows_version"] = platform.version()
            win_info["windows_build"] = self._get_windows_build()
            win_info["architecture"] = platform.architecture()[0]
            win_info["processor"] = platform.processor()
            
            # Información de instalación
            win_info["install_date"] = self._get_windows_install_date()
            win_info["boot_time"] = datetime.fromtimestamp(psutil.boot_time()).isoformat()
            win_info["uptime"] = str(datetime.now() - datetime.fromtimestamp(psutil.boot_time()))
            
            # Información de licencia y activación
            win_info.update(self._get_windows_activation_info())
            
        except Exception as e:
            win_info["error"] = str(e)
            
        return win_info
    
    def _get_windows_edition(self) -> str:
        """Obtiene la edición específica de Windows"""
        try:
            # Método 1: Usando winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                              r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                product_name = winreg.QueryValueEx(key, "ProductName")[0]
                edition = winreg.QueryValueEx(key, "EditionID")[0] if "EditionID" in [winreg.EnumValue(key, i)[0] for i in range(winreg.QueryInfoKey(key)[1])] else "Unknown"
                return f"{product_name} ({edition})"
        except:
            return "Windows Edition Unknown"
    
    def _get_windows_build(self) -> str:
        """Obtiene el build específico de Windows"""
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                              r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
                current_build = winreg.QueryValueEx(key, "CurrentBuild")[0]
                ubr = winreg.QueryValueEx(key, "UBR")[0] if "UBR" in [winreg.EnumValue(key, i)[0] for i in range(winreg.QueryInfoKey(key)[1])] else "0"
                return f"{current_build}.{ubr}"
        except:
            return platform.version()
    
    def _get_windows_install_date(self) -> str:
        """Obtiene la fecha de instalación de Windows"""
        try:
            result = subprocess.run(
                ['systeminfo'], 
                capture_output=True, 
                text=True, 
                encoding='utf-8'
            )
            for line in result.stdout.split('\n'):
                if 'Fecha de instalación original' in line or 'Original Install Date' in line:
                    return line.split(':', 1)[1].strip()
        except:
            pass
        return "No disponible"
    
    def _get_windows_activation_info(self) -> Dict:
        """Información de activación de Windows"""
        activation = {}
        try:
            result = subprocess.run(
                ['slmgr', '/dli'], 
                capture_output=True, 
                text=True, 
                encoding='utf-8'
            )
            activation["activation_status"] = "Activado" if "Licensed" in result.stdout else "No activado"
        except:
            activation["activation_status"] = "No disponible"
        
        return activation
    
    def get_detailed_hardware(self) -> Dict:
        """Hardware detallado"""
        hardware = {}
        
        try:
            # Información de CPU
            hardware["cpu"] = self._get_cpu_info()
            
            # Información de memoria RAM
            hardware["memory"] = self._get_memory_info()
            
            # Información de GPU
            hardware["gpu"] = self._get_gpu_info()
            
            # Información de motherboard
            hardware["motherboard"] = self._get_motherboard_info()
            
            # Información de BIOS
            hardware["bios"] = self._get_bios_info()
            
        except Exception as e:
            hardware["error"] = str(e)
            
        return hardware
    
    def _get_cpu_info(self) -> Dict:
        """Información detallada del CPU"""
        cpu_info = {}
        try:
            # Información básica
            cpu_info["physical_cores"] = psutil.cpu_count(logical=False)
            cpu_info["logical_cores"] = psutil.cpu_count(logical=True)
            cpu_info["max_frequency"] = f"{psutil.cpu_freq().max:.2f} MHz" if psutil.cpu_freq() else "N/A"
            cpu_info["current_frequency"] = f"{psutil.cpu_freq().current:.2f} MHz" if psutil.cpu_freq() else "N/A"
            
            # Información detallada usando WMI
            c = wmi.WMI()
            for processor in c.Win32_Processor():
                cpu_info["name"] = processor.Name
                cpu_info["manufacturer"] = processor.Manufacturer
                cpu_info["architecture"] = processor.Architecture
                cpu_info["l2_cache_size"] = f"{int(processor.L2CacheSize) if processor.L2CacheSize else 0} KB"
                cpu_info["l3_cache_size"] = f"{int(processor.L3CacheSize) if processor.L3CacheSize else 0} KB"
                break  # Solo el primer procesador
                
        except Exception as e:
            cpu_info["error"] = str(e)
            cpu_info["name"] = platform.processor()
            
        return cpu_info
    
    def _get_memory_info(self) -> Dict:
        """Información detallada de la memoria RAM"""
        memory_info = {}
        try:
            # Información básica
            mem = psutil.virtual_memory()
            memory_info["total_gb"] = f"{mem.total / (1024**3):.2f}"
            memory_info["available_gb"] = f"{mem.available / (1024**3):.2f}"
            memory_info["used_percent"] = f"{mem.percent}%"
            memory_info["used_gb"] = f"{mem.used / (1024**3):.2f}"
            
            # Información de módulos usando WMI
            c = wmi.WMI()
            memory_modules = []
            total_physical_memory = 0
            
            for mem_module in c.Win32_PhysicalMemory():
                module_info = {
                    "capacity_gb": f"{int(mem_module.Capacity) / (1024**3):.2f}",
                    "speed": f"{mem_module.Speed} MHz",
                    "manufacturer": mem_module.Manufacturer,
                    "part_number": mem_module.PartNumber,
                    "memory_type": self._get_memory_type(mem_module.MemoryType)
                }
                memory_modules.append(module_info)
                total_physical_memory += int(mem_module.Capacity)
            
            memory_info["modules"] = memory_modules
            memory_info["total_physical_gb"] = f"{total_physical_memory / (1024**3):.2f}"
            memory_info["modules_count"] = len(memory_modules)
            
        except Exception as e:
            memory_info["error"] = str(e)
            
        return memory_info
    
    def _get_memory_type(self, mem_type: int) -> str:
        """Convierte el tipo de memoria numérico a texto"""
        memory_types = {
            0: "Unknown",
            1: "Other",
            2: "DRAM",
            3: "Synchronous DRAM",
            4: "Cache DRAM",
            5: "EDO",
            6: "EDRAM",
            7: "VRAM",
            8: "SRAM",
            9: "RAM",
            10: "ROM",
            11: "Flash",
            12: "EEPROM",
            13: "FEPROM",
            14: "EPROM",
            15: "CDRAM",
            16: "3DRAM",
            17: "SDRAM",
            18: "SGRAM",
            19: "RDRAM",
            20: "DDR",
            21: "DDR2",
            22: "DDR2-FB-DIMM",
            24: "DDR3",
            25: "FBD2",
            26: "DDR4"
        }
        return memory_types.get(mem_type, f"Unknown ({mem_type})")
    
    def _get_gpu_info(self) -> List[Dict]:
        """Información de tarjetas gráficas"""
        gpu_list = []
        try:
            c = wmi.WMI()
            for gpu in c.Win32_VideoController():
                if gpu.Name and "Microsoft" not in gpu.Name and "Basic Display" not in gpu.Name:
                    gpu_info = {
                        "name": gpu.Name,
                        "adapter_ram": f"{int(gpu.AdapterRAM) / (1024**3):.2f} GB" if gpu.AdapterRAM else "N/A",
                        "driver_version": gpu.DriverVersion,
                        "driver_date": gpu.DriverDate,
                        "video_processor": gpu.VideoProcessor
                    }
                    gpu_list.append(gpu_info)
                    
        except Exception as e:
            gpu_list.append({"error": str(e)})
            
        return gpu_list if gpu_list else [{"status": "No se detectaron GPUs dedicadas"}]
    
    def _get_motherboard_info(self) -> Dict:
        """Información de la motherboard"""
        mb_info = {}
        try:
            c = wmi.WMI()
            for board in c.Win32_BaseBoard():
                mb_info["manufacturer"] = board.Manufacturer
                mb_info["product"] = board.Product
                mb_info["version"] = board.Version
                break
                
        except Exception as e:
            mb_info["error"] = str(e)
            
        return mb_info
    
    def _get_bios_info(self) -> Dict:
        """Información del BIOS"""
        bios_info = {}
        try:
            c = wmi.WMI()
            for bios in c.Win32_BIOS():
                bios_info["manufacturer"] = bios.Manufacturer
                bios_info["version"] = bios.Version
                bios_info["release_date"] = bios.ReleaseDate
                bios_info["serial_number"] = bios.SerialNumber
                break
                
        except Exception as e:
            bios_info["error"] = str(e)
            
        return bios_info
    
    def get_network_info(self) -> Dict:
        """Información de red detallada"""
        network = {}
        try:
            # Información de interfaces de red
            interfaces = []
            for interface_name, interface_addresses in psutil.net_if_addrs().items():
                interface_info = {
                    "name": interface_name,
                    "addresses": []
                }
                
                for address in interface_addresses:
                    addr_info = {
                        "family": "IPv4" if address.family == socket.AF_INET else "IPv6" if address.family == socket.AF_INET6 else "MAC",
                        "address": address.address,
                        "netmask": address.netmask,
                        "broadcast": address.broadcast
                    }
                    interface_info["addresses"].append(addr_info)
                
                interfaces.append(interface_info)
            
            network["interfaces"] = interfaces
            
            # Estadísticas de red
            net_io = psutil.net_io_counters()
            network["statistics"] = {
                "bytes_sent": f"{net_io.bytes_sent / (1024**2):.2f} MB",
                "bytes_recv": f"{net_io.bytes_recv / (1024**2):.2f} MB",
                "packets_sent": net_io.packets_sent,
                "packets_recv": net_io.packets_recv
            }
            
        except Exception as e:
            network["error"] = str(e)
            
        return network
    
    def get_storage_details(self) -> List[Dict]:
        """Información detallada de almacenamiento"""
        storage_list = []
        try:
            # Información de discos físicos
            c = wmi.WMI()
            for disk in c.Win32_DiskDrive():
                disk_info = {
                    "model": disk.Model,
                    "size_gb": f"{int(disk.Size) / (1024**3):.2f}" if disk.Size else "N/A",
                    "interface_type": disk.InterfaceType,
                    "media_type": disk.MediaType,
                    "partitions": []
                }
                
                # Información de particiones
                for partition in c.Win32_DiskPartition(DeviceID=disk.DeviceID):
                    partition_info = {
                        "device_id": partition.DeviceID,
                        "size_gb": f"{int(partition.Size) / (1024**3):.2f}" if partition.Size else "N/A",
                        "type": partition.Type
                    }
                    disk_info["partitions"].append(partition_info)
                
                storage_list.append(disk_info)
                
        except Exception as e:
            storage_list.append({"error": str(e)})
        
        return storage_list
    
    def get_performance_metrics(self) -> Dict:
        """Métricas de rendimiento en tiempo real"""
        metrics = {}
        try:
            # Uso de CPU
            metrics["cpu_usage_percent"] = f"{psutil.cpu_percent(interval=1)}%"
            
            # Uso de memoria
            mem = psutil.virtual_memory()
            metrics["memory_usage_percent"] = f"{mem.percent}%"
            metrics["memory_used_gb"] = f"{mem.used / (1024**3):.2f}"
            metrics["memory_available_gb"] = f"{mem.available / (1024**3):.2f}"
            
            # Uso de disco
            disk = psutil.disk_usage('/')
            metrics["disk_usage_percent"] = f"{disk.percent}%"
            metrics["disk_used_gb"] = f"{disk.used / (1024**3):.2f}"
            metrics["disk_free_gb"] = f"{disk.free / (1024**3):.2f}"
            
            # Temperatura (si está disponible)
            try:
                temps = psutil.sensors_temperatures()
                if temps:
                    metrics["temperatures"] = temps
            except:
                metrics["temperatures"] = "No disponible"
                
        except Exception as e:
            metrics["error"] = str(e)
            
        return metrics
    
    def get_windows_features(self) -> Dict:
        """Características específicas de Windows"""
        features = {}
        try:
            # Versión .NET Framework
            features["dotnet_versions"] = self._get_dotnet_versions()
            
            # Características de Windows
            features["windows_features"] = self._get_installed_features()
            
        except Exception as e:
            features["error"] = str(e)
            
        return features
    
    def _get_dotnet_versions(self) -> List[str]:
        """Obtiene las versiones de .NET Framework instaladas"""
        versions = []
        try:
            net_key = r"SOFTWARE\Microsoft\NET Framework Setup\NDP"
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, net_key) as key:
                for i in range(winreg.QueryInfoKey(key)[0]):
                    subkey_name = winreg.EnumKey(key, i)
                    with winreg.OpenKey(key, subkey_name) as subkey:
                        try:
                            version = winreg.QueryValueEx(subkey, "Version")[0]
                            versions.append(f"{subkey_name}: {version}")
                        except:
                            continue
        except:
            versions.append("No disponible")
        
        return versions
    
    def _get_installed_features(self) -> List[str]:
        """Obtiene características de Windows instaladas"""
        features = []
        try:
            result = subprocess.run(
                ['dism', '/online', '/get-features'], 
                capture_output=True, 
                text=True,
                encoding='utf-8'
            )
            for line in result.stdout.split('\n'):
                if 'Enabled' in line or 'Habilitado' in line:
                    features.append(line.strip())
        except:
            features.append("No disponible")
        
        return features[:10]  # Solo las primeras 10
    
    def get_security_status(self) -> Dict:
        """Estado de seguridad del sistema"""
        security = {}
        try:
            # Información de Windows Defender
            security["defender_status"] = self._get_defender_status()
            
            # Firewall
            security["firewall_status"] = self._get_firewall_status()
            
        except Exception as e:
            security["error"] = str(e)
            
        return security
    
    def _get_defender_status(self) -> str:
        """Estado de Windows Defender"""
        try:
            result = subprocess.run(
                ['powershell', 'Get-MpComputerStatus'], 
                capture_output=True, 
                text=True
            )
            return "Activo" if "AntivirusEnabled : True" in result.stdout else "Inactivo"
        except:
            return "No disponible"
    
    def _get_firewall_status(self) -> str:
        """Estado del Firewall de Windows"""
        try:
            result = subprocess.run(
                ['netsh', 'advfirewall', 'show', 'allprofiles'], 
                capture_output=True, 
                text=True
            )
            return "Activo" if "STATE ON" in result.stdout else "Inactivo"
        except:
            return "No disponible"
    
    def generate_detailed_report(self) -> str:
        """Genera un reporte detallado en texto"""
        system_data = self.get_system_summary()
        
        report = []
        report.append("=" * 80)
        report.append("INFORME DETALLADO DEL SISTEMA WINDOWS")
        report.append("=" * 80)
        
        # Información del sistema
        win_info = system_data["system_info"]
        report.append(f"\n💻 INFORMACIÓN DEL SISTEMA:")
        report.append(f"  Computadora: {win_info['computer_name']}")
        report.append(f"  Edición Windows: {win_info['windows_edition']}")
        report.append(f"  Build: {win_info['windows_build']}")
        report.append(f"  Arquitectura: {win_info['architecture']}")
        report.append(f"  Fecha instalación: {win_info['install_date']}")
        report.append(f"  Tiempo activo: {win_info['uptime']}")
        report.append(f"  Activación: {win_info['activation_status']}")
        
        # Hardware
        hardware = system_data["hardware_detailed"]
        report.append(f"\n🔧 HARDWARE DETALLADO:")
        report.append(f"  Procesador: {hardware['cpu']['name']}")
        report.append(f"  Núcleos: {hardware['cpu']['physical_cores']} físicos, {hardware['cpu']['logical_cores']} lógicos")
        report.append(f"  Frecuencia: {hardware['cpu']['current_frequency']}")
        report.append(f"  Memoria RAM: {hardware['memory']['total_gb']} GB ({hardware['memory']['modules_count']} módulos)")
        
        # GPU
        if hardware['gpu']:
            report.append(f"  Gráficos:")
            for gpu in hardware['gpu']:
                if 'name' in gpu:
                    report.append(f"    - {gpu['name']}")
        
        # Almacenamiento
        storage = system_data["storage_info"]
        report.append(f"\n💾 ALMACENAMIENTO:")
        for disk in storage:
            if 'model' in disk:
                report.append(f"  Disco: {disk['model']} - {disk['size_gb']} GB")
        
        # Rendimiento
        perf = system_data["performance_metrics"]
        report.append(f"\n📊 RENDIMIENTO ACTUAL:")
        report.append(f"  Uso CPU: {perf['cpu_usage_percent']}")
        report.append(f"  Uso RAM: {perf['memory_usage_percent']} ({perf['memory_used_gb']} GB usados)")
        report.append(f"  Uso Disco: {perf['disk_usage_percent']}")
        
        # Seguridad
        security = system_data["security_status"]
        report.append(f"\n🛡️ SEGURIDAD:")
        report.append(f"  Windows Defender: {security['defender_status']}")
        report.append(f"  Firewall: {security['firewall_status']}")
        
        report.append(f"\n⏰ Análisis generado: {system_data['analysis_timestamp']}")
        report.append("=" * 80)
        
        return "\n".join(report)

# Función principal para pruebas
def main():
    analyzer = WindowsDetailedAnalyzer()
    
    print("🔍 ANALIZADOR DETALLADO DE WINDOWS")
    print("Cargando información del sistema...\n")
    
    # Generar reporte detallado
    report = analyzer.generate_detailed_report()
    print(report)
    
    # Opcional: Guardar en archivo
    with open('analisis_windows_detallado.txt', 'w', encoding='utf-8') as f:
        f.write(report)
    print("\n💾 Reporte guardado en 'analisis_windows_detallado.txt'")

if __name__ == "__main__":
    main()