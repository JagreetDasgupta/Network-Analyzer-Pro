import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import time
import threading
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from ping3 import ping
import netifaces
import subprocess
import re
import json
import requests
from PIL import Image, ImageTk
import platform
import numpy as np
import who_is_on_my_wifi
import psutil
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# Import Scapy for DPI
try:
    from scapy.all import sniff
except ImportError:
    sniff = None

try:
    from mac_vendor_lookup import MacLookup
    mac_lookup = MacLookup()
except ImportError:
    mac_lookup = None

def lookup_vendor(mac):
    if mac_lookup:
        try:
            return mac_lookup.lookup(mac)
        except Exception:
            return "Unknown"
    return "Unknown"

def get_location():
    try:
        response = requests.get("http://ip-api.com/json", timeout=5)
        data = response.json()
        if data.get("status") == "success":
            city = data.get("city", "Unknown")
            region = data.get("regionName", "Unknown")
            country = data.get("country", "Unknown")
            return f"{city}, {region}, {country}"
        else:
            return "Unknown, Unknown, Unknown"
    except Exception as e:
        return f"Location Error: {e}"

def get_isp():
    try:
        response = requests.get("http://ip-api.com/json", timeout=5)
        data = response.json()
        if data.get("status") == "success":
            return data.get("isp", "Unknown ISP")
        else:
            return "Unknown ISP"
    except Exception as e:
        return f"ISP Error: {e}"

def get_dns_servers():
    try:
        if platform.system() == 'Windows':
            output = subprocess.check_output("ipconfig /all", universal_newlines=True)
            return re.findall(r"DNS Servers[^:]*:\s*(\d+\.\d+\.\d+\.\d+)", output)
        else:
            with open('/etc/resolv.conf') as f:
                return re.findall(r'nameserver\s+(\S+)', f.read())
    except Exception:
        return []

if platform.system() == "Windows":
    import pythoncom

import queue

class PacketEvent:
    def __init__(self, timestamp, raw_packet, protocol, src, dst, length, info=""):
        self.timestamp = timestamp
        self.raw_packet = raw_packet
        self.protocol = protocol
        self.src = src
        self.dst = dst
        self.length = length
        self.info = info

class PacketQueue:
    def __init__(self, maxsize=1000):
        self.q = queue.Queue(maxsize=maxsize)
        self.dropped = 0

    def put(self, packet):
        try:
            self.q.put_nowait(packet)
        except queue.Full:
            self.dropped += 1

    def get(self):
        try:
            return self.q.get(timeout=0.1)
        except queue.Empty:
            return None

class PacketProcessor:
    def process(self, pkt):
        timestamp = datetime.now().strftime("%H:%M:%S")
        src = "-"
        dst = "-"
        proto = "Unknown"
        length = len(pkt)
        info = pkt.summary() if hasattr(pkt, 'summary') else ""

        if hasattr(pkt, 'haslayer'):
            if pkt.haslayer("IP"):
                src = pkt["IP"].src
                dst = pkt["IP"].dst
                if pkt.haslayer("TCP"):
                    proto = "TCP"
                elif pkt.haslayer("UDP"):
                    proto = "UDP"
                elif pkt.haslayer("ICMP"):
                    proto = "ICMP"
                else:
                    proto = "IP"
            elif pkt.haslayer("ARP"):
                # fallback string if scapy ARP layer is not fully imported here
                src = pkt.src if hasattr(pkt, 'src') else "ARP Src"
                dst = pkt.dst if hasattr(pkt, 'dst') else "ARP Dst"
                
                try:
                    from scapy.layers.l2 import ARP
                    if pkt.haslayer(ARP):
                        arp_layer = pkt[ARP]
                        src = f"{arp_layer.hwsrc} ({arp_layer.psrc})"
                        if arp_layer.hwdst.lower() == "ff:ff:ff:ff:ff:ff": 
                            dst = "Broadcast"
                        elif arp_layer.hwdst == "00:00:00:00:00:00":
                            dst = arp_layer.pdst
                        else:
                            dst = f"{arp_layer.hwdst} ({arp_layer.pdst})"
                except ImportError:
                    pass
                proto = "ARP"
            else:
                proto = getattr(pkt, 'name', 'Unknown')
                
        return PacketEvent(timestamp, pkt, proto, src, dst, length, info)

from collections import deque
import time as time_sys

class AnomalyEvent:
    def __init__(self, timestamp, type_name, severity, description):
        self.timestamp = timestamp
        self.type = type_name
        self.severity = severity
        self.description = description

class AnomalyDetector:
    def __init__(self):
        self.port_scan_tracker = {}
        # remove maxlen to allow precise 1-second counting (can bounded manually if needed, or set large)
        self.packet_times = deque(maxlen=5000)
        self.recent_sources = deque(maxlen=100)
        self.anomalies = deque(maxlen=20)
        self._last_spike_alert = 0
        self._last_dom_alert = 0

    def feed(self, event):
        now = time_sys.time()
        
        # B. Traffic Spike (true sliding window for last 1 second, >500 pkts/s)
        self.packet_times.append(now)
        while self.packet_times and now - self.packet_times[0] > 1.0:
            self.packet_times.popleft()
            
        current_rate = len(self.packet_times)
        if current_rate > 500:
            if now - self._last_spike_alert > 2:
                self._add_anomaly(AnomalyEvent(event.timestamp, "Traffic Spike", "HIGH", f"Rate exceeded 500 packets/sec (Current rate: {current_rate}/s)"))
                self._last_spike_alert = now
                    
        src = event.src
        if src and src != "-":
            # C. Dominant Source (>70% of traffic in recent window)
            self.recent_sources.append(src)
            total = len(self.recent_sources)
            if total >= 50 and now - self._last_dom_alert > 5:
                counts = {}
                for s in self.recent_sources:
                    counts[s] = counts.get(s, 0) + 1
                for s, count in counts.items():
                    percentage = (count / total) * 100
                    if percentage > 70.0:
                        self._add_anomaly(AnomalyEvent(event.timestamp, "Dominant Source", "MEDIUM", f"Source {s} is consuming {percentage:.1f}% of recent traffic"))
                        self._last_dom_alert = now
                        break
                        
            # A. Port Scan (15 ports in 5 seconds from one IP)
            if event.protocol in ("TCP", "UDP"):
                try:
                    pkt = event.raw_packet
                    dport = None
                    if pkt.haslayer("TCP"):
                        dport = pkt["TCP"].dport
                    elif pkt.haslayer("UDP"):
                        dport = pkt["UDP"].dport

                    if dport:
                        if src not in self.port_scan_tracker:
                            self.port_scan_tracker[src] = deque()
                        tracker = self.port_scan_tracker[src]
                        tracker.append((now, dport))
                        
                        while tracker and now - tracker[0][0] > 5:
                            tracker.popleft()
                            
                        unique_ports = set(p for t, p in tracker)
                        if len(unique_ports) >= 15:
                            self._add_anomaly(AnomalyEvent(event.timestamp, "Port Scan", "HIGH", f"Possible port scan from {src} ({len(unique_ports)} ports in 5s)"))
                            tracker.clear()
                except Exception:
                    pass
                
    def _add_anomaly(self, anomaly):
        self.anomalies.append(anomaly)

    def get_anomalies(self):
        return list(self.anomalies)

class AnalysisEngine:
    def __init__(self):
        self.packet_rate = 0
        self.protocol_counts = {}
        self.top_talkers = {}
        self.total_packets = 0
        self.detector = AnomalyDetector()
        
        self._last_count = 0
        self._last_time = time_sys.time()

    def update(self, packet_event):
        self.total_packets += 1
        
        # update protocols
        proto = packet_event.protocol
        self.protocol_counts[proto] = self.protocol_counts.get(proto, 0) + packet_event.length
        
        # update talkers
        if packet_event.src != "-":
            self.top_talkers[packet_event.src] = self.top_talkers.get(packet_event.src, 0) + 1
            
        self.detector.feed(packet_event)

    def get_snapshot(self):
        now = time_sys.time()
        dt = now - self._last_time
        if dt >= 1.0:
            self.packet_rate = int((self.total_packets - self._last_count) / dt)
            self._last_count = self.total_packets
            self._last_time = now
            
        return {
            'packet_rate': self.packet_rate,
            'protocol_counts': dict(self.protocol_counts),
            'top_talkers': dict(sorted(self.top_talkers.items(), key=lambda item: item[1], reverse=True)[:10]),
            'total_packets': self.total_packets
        }
        
    def get_anomalies(self):
        return self.detector.get_anomalies()

class WorkerPool:
    def __init__(self, num_workers, packet_queue, processor, engine, ui_callback=None):
        self.num_workers = num_workers
        self.packet_queue = packet_queue
        self.processor = processor
        self.engine = engine
        self.ui_callback = ui_callback
        self.threads = []
        self.running = False

    def start(self):
        self.running = True
        for _ in range(self.num_workers):
            t = threading.Thread(target=self._worker_loop, daemon=True)
            self.threads.append(t)
            t.start()

    def _worker_loop(self):
        while self.running:
            raw_pkt = self.packet_queue.get()
            if raw_pkt is not None:
                event = self.processor.process(raw_pkt)
                self.engine.update(event)
                if self.ui_callback:
                    self.ui_callback(event)

import os

class NetworkAI:
    def __init__(self):
        import os
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.prev_snapshot = None
        self.last_intent = None
        self.last_explanation_style = 0
        self.last_api_call_time = 0
        self.last_query = None
        self.is_request_active = False

    def chat(self, user_input, snapshot, anomalies, history):
        import time

        # 🔒 Prevent duplicate queries
        if user_input == self.last_query:
            return "Already answered that. Ask something new."
        self.last_query = user_input

        # 🔒 Prevent concurrent calls
        if self.is_request_active:
            return "Still processing previous request..."

        # 🔒 Rate limit (3 seconds)
        current_time = time.time()
        if current_time - self.last_api_call_time < 3:
            return "Hold on a second... processing previous request."

        self.last_api_call_time = current_time
        self.is_request_active = True

        rate = snapshot.get("packet_rate", 0)
        protos = snapshot.get("protocol_counts", {})
        talkers = snapshot.get("top_talkers", {})

        prev_rate = self.prev_snapshot.get("packet_rate", 0) if self.prev_snapshot else rate
        prev_protos = self.prev_snapshot.get("protocol_counts", {}) if self.prev_snapshot else protos

        anom_list = [f"[{a.severity}] {a.type}: {a.description}" for a in anomalies[-3:]]
        dominant_proto = max(protos, key=protos.get) if protos else "None"
        prev_dominant = max(prev_protos, key=prev_protos.get) if prev_protos else dominant_proto
        top_device = list(talkers.keys())[0] if talkers else "None"

        rate_change = "stable"
        if rate > prev_rate * 1.5 and rate > 100:
            rate_change = "significant increase"
        elif rate < prev_rate * 0.5:
            rate_change = "significant decrease"

        system_prompt = (
            "You are a highly intelligent network assistant. "
            "Explain like a real engineer. Use reasoning.\n\n"
            "Structure:\n1. What is happening\n2. Why\n3. Is it safe\n4. What it means"
        )

        prompt = f"""
Current Rate: {rate} (Previous: {prev_rate})
Change: {rate_change}
Dominant Protocol: {dominant_proto} (Previous: {prev_dominant})
Top Device: {top_device}
Protocols: {protos}
Anomalies: {anom_list}

User: {user_input}
"""

        # 🔥 API CALL
        if self.api_key:
            try:
                import urllib.request, json

                print("AI API CALLED")

                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={self.api_key}"
                req = urllib.request.Request(url, headers={
                    "Content-Type": "application/json"
                })

                data = json.dumps({
                    "contents": [
                        {
                            "parts": [
                                {"text": system_prompt + "\n\n" + prompt}
                            ]
                        }
                    ]
                }).encode("utf-8")

                with urllib.request.urlopen(req, data=data, timeout=7) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                    self.prev_snapshot = snapshot
                    self.is_request_active = False
                    return res["candidates"][0]["content"]["parts"][0]["text"].strip()

            except Exception as e:
                self.is_request_active = False
                return "AI temporarily unavailable. Using local analysis."

        # 🔁 FALLBACK LOGIC (cleaned)
        self.is_request_active = False
        self.prev_snapshot = snapshot

        if dominant_proto == "TCP":
            reason = "active downloads or browsing"
        elif dominant_proto == "UDP":
            reason = "streaming or gaming"
        elif dominant_proto == "ARP":
            reason = "device discovery traffic (normal background noise)"
        else:
            reason = "general traffic"

        response = []

        if rate_change == "significant increase":
            response.append(f"Traffic has increased sharply from {prev_rate} to {rate} packets/sec.")

        response.append(f"Most traffic is coming from {top_device} using {dominant_proto}.")
        response.append(f"This usually indicates {reason}.")

        if anom_list:
            response.append(f"There is a notable anomaly: {anom_list[0]}.")

        if dominant_proto == "ARP":
            response.append("This is generally normal and not a concern.")
        else:
            response.append("Check if this device is actively being used.")

        return " ".join(response)

class WiFiAnalyzerPro:
    def __init__(self, root):
        self.root = root
        self.root.title("Network Analyzer Pro")
        self.create_menu()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after_idle(self.root.attributes, '-topmost', False)
        
        # Data containers
        self.signal_data = []
        self.timestamps = []
        self.start_time = time.time()
        self.logo_images = {}
        self.ping_history = []
        
        # Cached network data (updated in background threads)
        self.current_wifi_info = {}
        self.current_latency = {}
        self.current_service_latency = {}
        self.current_location = "Scanning..."
        self.current_isp = "-"
        self.current_dns = "-"
        
        # After IDs for scheduled updates
        self.devices_tree_after_id = None
        self.routing_table_after_id = None
        self.arp_table_after_id = None
        self.data_update_after_id = None

        # WiFi devices info (from who_is_on_my_wifi)
        self.router_name = "Scanning..."
        self.total_devices = "-"
        self.devices_list = []

        self.speed_test_active = False
        self.traffic_log_file = "traffic_log.csv"
        self.init_traffic_log()
        self.load_logos()

        # Phase 1: Pipeline Initialization
        self.packet_queue = PacketQueue(maxsize=1000)
        self.processor = PacketProcessor()
        self.analysis_engine = AnalysisEngine()
        self.network_ai = NetworkAI()
        self.ai_chat_history = []
        self.ui_packet_queue = queue.Queue(maxsize=1000)

        def ui_callback(event):
            if getattr(self, 'dpi_running', False):
                try:
                    self.ui_packet_queue.put_nowait(event)
                except queue.Full:
                    pass

        self.worker_pool = WorkerPool(num_workers=2, packet_queue=self.packet_queue, processor=self.processor, engine=self.analysis_engine, ui_callback=ui_callback)
        self.worker_pool.start()

        self.create_widgets()

        # Start background threads
        threading.Thread(target=self.update_wifi_devices_thread, daemon=True).start()
        threading.Thread(target=self.traffic_logger, daemon=True).start()
        threading.Thread(target=self.update_network_info, daemon=True).start()
        threading.Thread(target=self.update_external_info, daemon=True).start()

        # Safe update wrappers
        if hasattr(self, 'update_devices_tree'): self.update_devices_tree()
        if hasattr(self, 'update_routing_table'): self.update_routing_table()
        if hasattr(self, 'update_arp_table'): self.update_arp_table()
        if hasattr(self, 'update_data'): self.update_data()

    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        analysis_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Analysis", menu=analysis_menu)
        analysis_menu.add_command(label="Channel Congestion", command=self.open_channel_congestion_window)
        analysis_menu.add_command(label="Traffic Logs", command=self.open_traffic_log_window)
        analysis_menu.add_command(label="Generate PDF Report", command=self.generate_pdf_report)
        analysis_menu.add_command(label="Deep Packet Inspection", command=self.open_dpi_window)

    def init_traffic_log(self):
        if not os.path.exists(self.traffic_log_file):
            with open(self.traffic_log_file, "w") as f:
                f.write("timestamp,bytes_sent,bytes_recv\n")

    def traffic_logger(self):
        while True:
            counters = psutil.net_io_counters()
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            line = f"{timestamp},{counters.bytes_sent},{counters.bytes_recv}\n"
            with open(self.traffic_log_file, "a") as f:
                f.write(line)
            time.sleep(10)

    def load_logos(self):
        logo_dir = r'C:\Users\jagre\OneDrive\Desktop\Network Project\logos'
        logo_files = {
            'Google': 'google.png',
            'Facebook': 'facebook.png',
            'X': 'x.png',
            'YouTube': 'youtube.png',
            'Cloudflare': 'cloudflare.png',
            'Gateway': 'gateway.png',
            'Instagram': 'instagram.png'
        }
        self.logo_images = {}
        for service, filename in logo_files.items():
            try:
                path = os.path.join(logo_dir, filename)
                img = Image.open(path).convert('RGBA')
                background = Image.new('RGBA', img.size, (255, 255, 255))
                alpha_composite = Image.alpha_composite(background, img)
                img = alpha_composite.convert('RGB').resize((24, 24), Image.Resampling.LANCZOS)
                self.logo_images[service] = ImageTk.PhotoImage(img)
            except Exception as e:
                print(f"Error loading {service} logo: {str(e)[:100]}...")
                self.logo_images[service] = None

    def create_widgets(self):
        top_bar = ttk.Frame(self.root)
        top_bar.pack(fill="x", pady=(0,5))

        ttk.Button(
            top_bar,
            text="Advanced Analyzer",
            command=self.open_advanced_window
        ).pack(side="right", padx=10)

        content_frame = ttk.Frame(self.root)
        content_frame.pack(padx=10, pady=10, fill='both', expand=True)
        info_frame = ttk.LabelFrame(content_frame, text="Network Status")
        info_frame.pack(fill='x', pady=5)
        for col_idx in range(5):
            info_frame.columnconfigure(col_idx, weight=1, minsize=150, uniform="status_col")
        btn_frame = ttk.Frame(info_frame)
        ttk.Button(btn_frame, text="Speed Test", command=self.run_speed_test).pack(side='left', padx=2)
        ttk.Button(btn_frame, text="Exit", command=self.on_close).pack(side='left', padx=2)
        self.info_labels = {}
        self.info_labels["row0"] = [
            ttk.Label(info_frame, text="SSID: Scanning...", anchor='w'),
            ttk.Label(info_frame, text="IP: -", anchor='w'),
            ttk.Label(info_frame, text="Gateway: -", anchor='w'),
            ttk.Label(info_frame, text="Subnet Mask: -", anchor='w'),
            btn_frame
        ]
        for col_idx, widget in enumerate(self.info_labels["row0"]):
            widget.grid(row=0, column=col_idx, sticky='ew', padx=10, pady=2)
        self.info_labels["row1"] = [
            ttk.Label(info_frame, text="Channel: -", anchor='w'),
            ttk.Label(info_frame, text="Signal: - dBm", anchor='w'),
            ttk.Label(info_frame, text="Internet Speed: ↓ - / ↑ - Mbps", anchor='w'),
            ttk.Label(info_frame, text="DNS: -", anchor='w'),
            ttk.Label(info_frame, text="", anchor='w')
        ]
        self.info_labels["row2"] = [
            ttk.Label(info_frame, text="Ping: - ms", anchor='w'),
            ttk.Label(info_frame, text="Jitter: - ms", anchor='w'),
            ttk.Label(info_frame, text="Devices: -", anchor='w'),
            ttk.Label(info_frame, text="ISP: -", anchor='w'),
            ttk.Label(info_frame, text="", anchor='w')
        ]
        self.info_labels["row3"] = [
            ttk.Label(info_frame, text="WiFi Band: -", anchor='w'),
            ttk.Label(info_frame, text="WiFi Standard: -", anchor='w'),
            ttk.Label(info_frame, text="Protocol: -", anchor='w'),
            ttk.Label(info_frame, text="", anchor='w'),
            ttk.Label(info_frame, text="", anchor='w')
        ]
        self.info_labels["row4"] = [
            ttk.Label(info_frame, text="Security: -", anchor='w'),
            ttk.Label(info_frame, text="Host Name: -", anchor='w'),
            ttk.Label(info_frame, text="Router MAC: -", anchor='w'),
            ttk.Label(info_frame, text="", anchor='w'),
            ttk.Label(info_frame, text="", anchor='w')
        ]
        self.info_labels["row5"] = [
            ttk.Label(info_frame, text="Host MAC: -", anchor='w'),
            ttk.Label(info_frame, text="Router Name: -", anchor='w'),
            ttk.Label(info_frame, text="Location: Scanning...", anchor='w'),
            ttk.Label(info_frame, text="", anchor='w'),
            ttk.Label(info_frame, text="", anchor='w')
        ]
        for r_i, r_key in enumerate(["row1", "row2", "row3", "row4", "row5"], start=1):
            for c_i, label in enumerate(self.info_labels[r_key]):
                label.grid(row=r_i, column=c_i, sticky='ew', padx=10, pady=2)
        latency_devices_frame = ttk.Frame(content_frame)
        latency_devices_frame.pack(fill='x', pady=5)
        latency_frame = ttk.LabelFrame(latency_devices_frame, text="Service Latency")
        latency_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        self.services = {
            'Google': 'google.com',
            'Facebook': 'facebook.com',
            'X': 'x.com',
            'YouTube': 'youtube.com',
            'Cloudflare': '1.1.1.1',
            'Instagram': 'instagram.com',
            'Gateway': None
        }
        self.latency_labels = {}
        for i, (service, _) in enumerate(self.services.items()):
            row_frame = ttk.Frame(latency_frame)
            row_frame.grid(row=i, column=0, sticky='w', pady=2)
            logo_label = ttk.Label(row_frame)
            if service in self.logo_images and self.logo_images[service]:
                logo_label.config(image=self.logo_images[service])
            else:
                logo_label.config(text="[LOGO]")
            logo_label.pack(side='left', padx=5)
            ttk.Label(row_frame, text=f"{service}:").pack(side='left')
            self.latency_labels[service] = ttk.Label(row_frame, text="Measuring...")
            self.latency_labels[service].pack(side='left', padx=5)
        interface_frame = ttk.LabelFrame(latency_devices_frame, text="Interface Table")
        interface_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        self.interface_text = tk.Text(interface_frame, height=10)
        self.interface_text.pack(side='left', fill='both', expand=True)
        interface_scroll = ttk.Scrollbar(interface_frame, orient="vertical", command=self.interface_text.yview)
        self.interface_text.configure(yscrollcommand=interface_scroll.set)
        interface_scroll.pack(side='right', fill='y')
        devices_frame = ttk.LabelFrame(latency_devices_frame, text="Connected Devices")
        devices_frame.pack(side='left', fill='both', expand=True)
        columns = ("IP", "MAC", "Name")
        self.devices_tree = ttk.Treeview(devices_frame, columns=columns, show='headings')
        self.devices_tree.heading("IP", text="IP Address")
        self.devices_tree.heading("MAC", text="MAC Address")
        self.devices_tree.heading("Name", text="Device Name")
        self.devices_tree.column("IP", width=100)
        self.devices_tree.column("MAC", width=140)
        self.devices_tree.column("Name", width=140)
        vsb = ttk.Scrollbar(devices_frame, orient="vertical", command=self.devices_tree.yview)
        self.devices_tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side='right', fill='y')
        self.devices_tree.pack(side='left', fill='both', expand=True)
        routing_arp_frame = ttk.Frame(content_frame)
        routing_arp_frame.pack(fill='both', expand=True, pady=5)
        routing_frame = ttk.LabelFrame(routing_arp_frame, text="Routing Table")
        routing_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        self.routing_text = tk.Text(routing_frame, height=10)
        self.routing_text.pack(side='left', fill='both', expand=True)
        routing_scroll = ttk.Scrollbar(routing_frame, orient="vertical", command=self.routing_text.yview)
        self.routing_text.configure(yscrollcommand=routing_scroll.set)
        routing_scroll.pack(side='right', fill='y')
        arp_frame = ttk.LabelFrame(routing_arp_frame, text="ARP Table")
        arp_frame.pack(side='left', fill='both', expand=True)
        self.arp_text = tk.Text(arp_frame, height=10)
        self.arp_text.pack(side='left', fill='both', expand=True)
        arp_scroll = ttk.Scrollbar(arp_frame, orient="vertical", command=self.arp_text.yview)
        self.arp_text.configure(yscrollcommand=arp_scroll.set)
        arp_scroll.pack(side='right', fill='y')
        graph_frame = ttk.LabelFrame(content_frame, text="Signal Strength History")
        graph_frame.pack(fill='both', expand=True, pady=5)
        self.fig, self.ax = plt.subplots(figsize=(8, 4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)
        self.ax.set_xlabel('Elapsed Time (seconds)', fontsize=10)
        self.ax.set_ylabel('Signal Strength (dBm)', fontsize=10)
        self.ax.grid(True, linestyle=':', alpha=0.7)
        plt.tight_layout()

        # Anomalies Panel
        anomalies_frame = ttk.LabelFrame(content_frame, text="Anomalies")
        anomalies_frame.pack(fill='both', expand=False, pady=5)
        
        self.anomalies_text = tk.Text(anomalies_frame, height=5, state='disabled', bg='#222222', fg='#ff5555')
        self.anomalies_text.pack(side='left', fill='both', expand=True)
        anom_scroll = ttk.Scrollbar(anomalies_frame, orient="vertical", command=self.anomalies_text.yview)
        self.anomalies_text.configure(yscrollcommand=anom_scroll.set)
        anom_scroll.pack(side='right', fill='y')
        
        # Start Anomaly UI updater
        self.update_anomalies_ui()

    def update_anomalies_ui(self):
        try:
            anomalies = self.analysis_engine.get_anomalies()
            recent_anomalies = anomalies[-5:]
            
            # Change detection
            if getattr(self, '_last_rendered_anomalies', None) == recent_anomalies:
                self.root.after(500, self.update_anomalies_ui)
                return
            self._last_rendered_anomalies = recent_anomalies
            
            self.anomalies_text.configure(state='normal')
            self.anomalies_text.delete('1.0', tk.END)
            for anomaly in recent_anomalies:
                self.anomalies_text.insert(tk.END, f"[{anomaly.timestamp}] [{anomaly.severity}] {anomaly.type} - {anomaly.description}\n")
            self.anomalies_text.configure(state='disabled')
        except Exception as e:
            print(f"Error updating anomalies UI: {e}")
            
        self.root.after(500, self.update_anomalies_ui)

    def update_devices_tree(self):
        for item in self.devices_tree.get_children():
            self.devices_tree.delete(item)
        for record in getattr(self, "devices_list", []):
            if len(record) >= 6:
                ip = record[1]
                mac = record[3]
                dev_name = record[5]
                if dev_name.lower() == "unknown" or not dev_name.strip():
                    dev_name = lookup_vendor(mac)
                self.devices_tree.insert("", "end", values=(ip, mac, dev_name))
        self.devices_tree_after_id = self.root.after(2000, self.update_devices_tree)

    def update_routing_table(self):
        try:
            routing_output = subprocess.check_output("route print", shell=True, universal_newlines=True)
            lines = routing_output.splitlines()
            interface_lines = []
            route_table_lines = []
            in_route_table = False
            for line in lines:
                if line.strip().startswith("IPv4 Route Table"):
                    in_route_table = True
                if in_route_table:
                    route_table_lines.append(line)
                else:
                    interface_lines.append(line)
            self.routing_text.delete("1.0", tk.END)
            self.routing_text.insert(tk.END, "\n".join(route_table_lines))
            self.interface_text.delete("1.0", tk.END)
            self.interface_text.insert(tk.END, "\n".join(interface_lines))
        except Exception as e:
            self.routing_text.delete("1.0", tk.END)
            self.routing_text.insert(tk.END, f"Error retrieving routing table: {e}")
            self.interface_text.delete("1.0", tk.END)
            self.interface_text.insert(tk.END, f"Error retrieving interface list: {e}")
        self.routing_table_after_id = self.root.after(10000, self.update_routing_table)

    def update_arp_table(self):
        try:
            arp_output = subprocess.check_output("arp -a", shell=True, universal_newlines=True)
            self.arp_text.delete("1.0", tk.END)
            self.arp_text.insert(tk.END, arp_output)
        except Exception as e:
            self.arp_text.delete("1.0", tk.END)
            self.arp_text.insert(tk.END, f"Error retrieving ARP table: {e}")
        self.arp_table_after_id = self.root.after(10000, self.update_arp_table)

    def get_wifi_info(self):
        try:
            result = subprocess.check_output("netsh wlan show interfaces", shell=True,
                                             stderr=subprocess.STDOUT, universal_newlines=True)
            ssid = re.search(r"SSID\s*:\s*(.+?)\s*\r?\n", result).group(1).strip()
            percent_signal = int(re.search(r"Signal\s*:\s*(\d+)%", result).group(1))
            channel = re.search(r"Channel\s*:\s*(\d+)", result).group(1)
            radio_type = re.search(r"Radio type\s*:\s*(.+?)\s*\r?\n", result).group(1)
            auth = re.search(r"Authentication\s*:\s*(.+?)\s*\r?\n", result).group(1)
            gateways = netifaces.gateways()
            gateway_info = gateways['default'][netifaces.AF_INET]
            gateway_ip = gateway_info[0]
            iface = gateway_info[1]
            mac = re.search(r"Physical address\s*:\s*(.+?)\s*\r?\n", result).group(1)
            router_mac = self.get_router_mac(gateway_ip)
            band = "5 GHz" if int(channel) > 14 else "2.4 GHz"
            wifi_standard = self.detect_wifi_standard(radio_type)
            netmask = netifaces.ifaddresses(iface)[netifaces.AF_INET][0]['netmask']
            try:
                import pywifi
                wifi = pywifi.PyWiFi()
                iface_obj = wifi.interfaces()[0]
                iface_obj.scan()
                time.sleep(2)
                results = iface_obj.scan_results()
                for network in results:
                    if network.ssid == ssid:
                        signal = network.signal
                        break
                else:
                    signal = (percent_signal * 0.5) - 100
            except:
                signal = (percent_signal * 0.5) - 100
            return {
                'ssid': ssid,
                'signal': signal,
                'channel': channel,
                'ip': gateway_ip,
                'gateway': gateway_ip,
                'wifi_version': radio_type,
                'wifi_standard': wifi_standard,
                'security': auth,
                'band': band,
                'host_name': platform.node(),
                'host_mac': mac,
                'router_mac': router_mac,
                'netmask': netmask
            }
        except Exception as e:
            print(f"Network scan error: {e}")
            return {}

    def detect_wifi_standard(self, radio_type):
        wifi_standards = {
            '802.11ax 6ghz': 'Wi-Fi 6E',
            '802.11ax': 'Wi-Fi 6',
            '802.11ac': 'Wi-Fi 5',
            '802.11n': 'Wi-Fi 4',
            '802.11g': 'Wi-Fi 3',
            '802.11b': 'Wi-Fi 1',
            '802.11a': 'Wi-Fi 2',
            '802.11be': 'Wi-Fi 7'
        }
        radio_lower = radio_type.lower()
        for protocol in sorted(wifi_standards.keys(), key=len, reverse=True):
            if radio_lower.startswith(protocol):
                return wifi_standards[protocol]
        return "Unknown"

    def get_router_mac(self, gateway_ip):
        try:
            arp_result = subprocess.check_output(f"arp -a {gateway_ip}", shell=True,
                                                 stderr=subprocess.STDOUT, universal_newlines=True)
            return re.search(r"([0-9A-Fa-f]{2}(?:-[0-9A-Fa-f]{2}){5})", arp_result).group(0)
        except:
            return "Unknown"

    def update_graph(self):
        self.ax.clear()
        current_time = time.time() - self.start_time
        while self.timestamps and (current_time - self.timestamps[0]) > 30:
            self.timestamps.pop(0)
            self.signal_data.pop(0)
        if self.timestamps:
            self.ax.plot(self.timestamps, self.signal_data, 'b-o', markersize=5, linewidth=1, markevery=2)
            self.ax.set_xlabel('Elapsed Time (seconds)', fontsize=10)
            self.ax.set_ylabel('Signal Strength (dBm)', fontsize=10)
            self.ax.set_xlim(max(0, current_time-30), current_time)
            self.ax.set_xticks(range(int(max(0, current_time-30)), int(current_time)+1, 5))
            self.ax.grid(True, alpha=0.3)
            self.canvas.draw()

    def measure_latency(self, wifi_info=None):
        if wifi_info is None:
            wifi_info = self.get_wifi_info()
        gateway = wifi_info.get('gateway', '')
        try:
            pings = []
            for _ in range(5):
                lat = ping(gateway, timeout=1)
                if lat is not None:
                    measured = lat * 1000
                    pings.append(max(measured, 1))
            if pings:
                avg_ping = sum(pings) / len(pings)
                jitter = np.std(pings)
                self.ping_history = pings[-10:]
                return {'ping': avg_ping, 'jitter': jitter}
        except Exception as e:
            print(f"Ping error: {e}")
        return {'ping': None, 'jitter': None}

    def measure_service_latency(self, wifi_info=None):
        if wifi_info is None:
            wifi_info = self.get_wifi_info()
        results = {}
        for service, target in self.services.items():
            try:
                host = target or wifi_info.get('gateway', '')
                lat = ping(host, timeout=1) if host else None
                if lat is not None:
                    measured = lat * 1000
                    results[service] = f"{max(measured, 1):.1f} ms"
                else:
                    results[service] = "Timeout"
            except:
                results[service] = "Error"
        return results

    def update_network_info(self):
        while True:
            info = self.get_wifi_info()
            self.current_wifi_info = info
            self.current_latency = self.measure_latency(info)
            self.current_service_latency = self.measure_service_latency(info)
            if info.get('signal') is not None:
                self.signal_data.append(info.get('signal'))
                self.timestamps.append(time.time() - self.start_time)
            time.sleep(1)

    def update_external_info(self):
        while True:
            self.current_location = get_location()
            self.current_isp = get_isp()
            dns_list = get_dns_servers()
            self.current_dns = dns_list[0] if dns_list else "-"
            time.sleep(10)

    def update_data(self):
        wifi_info = self.current_wifi_info
        latency = self.current_latency
        service_latency = self.current_service_latency
        location = self.current_location
        isp_name = self.current_isp
        primary_dns = self.current_dns

        self.info_labels['row0'][0].config(text=f"SSID: {wifi_info.get('ssid', '-')}")
        self.info_labels['row0'][1].config(text=f"IP: {wifi_info.get('ip', '-')}")
        self.info_labels['row0'][2].config(text=f"Gateway: {wifi_info.get('gateway', '-')}")
        self.info_labels['row0'][3].config(text=f"Subnet Mask: {wifi_info.get('netmask', '-')}")
        self.info_labels['row1'][3].config(text=f"DNS: {primary_dns}")
        self.info_labels['row2'][3].config(text=f"ISP: {isp_name}")
        self.info_labels['row5'][2].config(text=f"Location: {location}")
        self.info_labels['row1'][0].config(text=f"Channel: {wifi_info.get('channel', '-')}")
        signal_val = wifi_info.get('signal')
        self.info_labels['row1'][1].config(text=f"Signal: {signal_val:.1f} dBm" if signal_val is not None else "Signal: -")
        self.info_labels['row2'][0].config(text=f"Ping: {latency.get('ping'):.1f} ms" if latency.get('ping') else "Ping: -")
        self.info_labels['row2'][1].config(text=f"Jitter: {latency.get('jitter'):.1f} ms" if latency.get('jitter') else "Jitter: -")
        self.info_labels['row2'][2].config(text=f"Devices: {self.total_devices}")
        self.info_labels['row3'][0].config(text=f"WiFi Band: {wifi_info.get('band', '-')}")
        self.info_labels['row3'][1].config(text=f"WiFi Standard: {wifi_info.get('wifi_standard', '-')}")
        self.info_labels['row3'][2].config(text=f"Protocol: {wifi_info.get('wifi_version', '-')}")
        self.info_labels['row4'][0].config(text=f"Security: {wifi_info.get('security', '-')}")
        self.info_labels['row4'][1].config(text=f"Host Name: {wifi_info.get('host_name', '-')}")
        self.info_labels['row4'][2].config(text=f"Router MAC: {wifi_info.get('router_mac', '-')}")
        self.info_labels['row5'][0].config(text=f"Host MAC: {wifi_info.get('host_mac', '-')}")
        self.info_labels['row5'][1].config(text=f"Router Name: {self.router_name}")

        for service, label in self.latency_labels.items():
            label.config(text=service_latency.get(service, 'N/A'))

        self.update_graph()
        self.data_update_after_id = self.root.after(200, self.update_data)

    def run_speed_test(self):
        def speed_test_thread():
            self.speed_test_active = True
            self.root.after(0, lambda: self.info_labels['row1'][2].config(
                text="Internet Speed: ↓ - / ↑ - Mbps (Test in progress...)"
            ))
            try:
                FAST_PATH = r"C:\Users\jagre\AppData\Roaming\npm\fast.cmd"
                result = subprocess.run([FAST_PATH, "--upload", "--json"], capture_output=True, text=True)
                data = json.loads(result.stdout)
                download_speed = data.get("downloadSpeed", 0)
                upload_speed = data.get("uploadSpeed", 0)
                self.root.after(0, lambda: self.info_labels['row1'][2].config(
                    text=f"Internet Speed: ↓ {download_speed:.1f} Mbps / ↑ {upload_speed:.1f} Mbps"
                ))
            except Exception as e:
                self.root.after(0, lambda e=e: self.info_labels['row1'][2].config(
                    text=f"Internet Speed Test Error: {e}"
                ))
            self.speed_test_active = False
        threading.Thread(target=speed_test_thread).start()

    def update_wifi_devices_thread(self):
        if platform.system() == "Windows":
            pythoncom.CoInitialize()
        while True:
            try:
                devices = who_is_on_my_wifi.who(10)
                router = None
                for entry in devices:
                    dev_name = entry[5]
                    if "router" in dev_name.lower():
                        router = dev_name
                if router:
                    router = re.sub(r'\s*\(router\)$', '', router, flags=re.IGNORECASE)
                self.router_name = router if router else "Not detected"
                self.total_devices = len(devices)
                self.devices_list = devices
            except Exception as e:
                print("Error scanning WiFi devices:", e)
                self.router_name = "Error"
                self.total_devices = "Error"
                self.devices_list = []
            time.sleep(10)

    def perform_channel_congestion_analysis(self):
        try:
            import pywifi
            wifi = pywifi.PyWiFi()
            iface = wifi.interfaces()[0]
            iface.scan()
            time.sleep(3)
            results = iface.scan_results()
            congestion = {}
            hidden_count = 0
            for net in results:
                if not net.ssid:
                    hidden_count += 1
                freq_mhz = net.freq / 1000.0
                if freq_mhz < 3000:
                    ch = int((freq_mhz - 2407) / 5)
                else:
                    ch = int((freq_mhz - 5000) / 5)
                congestion[ch] = congestion.get(ch, 0) + 1
            return congestion, hidden_count
        except Exception as e:
            print("Channel congestion analysis error:", e)
            return {}, 0

    def open_channel_congestion_window(self):
        congestion, hidden_count = self.perform_channel_congestion_analysis()
        window = tk.Toplevel(self.root)
        window.title("Channel Congestion Analysis")
        text = tk.Text(window, width=50, height=15)
        text.pack(fill='both', expand=True)
        text.insert(tk.END, "Channel Congestion Analysis:\n\n")
        for ch, count in sorted(congestion.items()):
            text.insert(tk.END, f"Channel {ch}: {count} network(s)\n")
        text.insert(tk.END, f"\nHidden Networks Detected: {hidden_count}\n")

    def open_traffic_log_window(self):
        window = tk.Toplevel(self.root)
        window.title("Network Traffic Logs")
        text = tk.Text(window, width=60, height=20)
        text.pack(fill='both', expand=True)
        if os.path.exists(self.traffic_log_file):
            with open(self.traffic_log_file, "r") as f:
                content = f.read()
            text.insert(tk.END, content)
        else:
            text.insert(tk.END, "No traffic log found.")

    def generate_pdf_report(self):
        pdf_file = filedialog.asksaveasfilename(defaultextension=".pdf",
                                                filetypes=[("PDF Files", "*.pdf")],
                                                title="Save PDF Report as")
        if not pdf_file:
            return
        try:
            c = canvas.Canvas(pdf_file, pagesize=letter)
            width, height = letter
            margin = 50
            y = height - margin

            # Title
            c.setFont("Helvetica-Bold", 16)
            c.drawString(margin, y, "Network Monitoring Report")
            y -= 20
            c.setFont("Helvetica", 10)
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            c.drawString(margin, y, f"Report generated: {now}")
            y -= 15
            c.line(margin, y, width - margin, y)
            y -= 25

            # Section: Current Network Status
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y, "Current Network Status:")
            y -= 15
            c.setFont("Helvetica", 10)
            wifi_info = self.current_wifi_info
            for key, value in wifi_info.items():
                c.drawString(margin + 10, y, f"{key}: {value}")
                y -= 12
                if y < margin:
                    c.showPage()
                    y = height - margin
            y -= 10

            # Section: External Info
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y, "External Info:")
            y -= 15
            c.setFont("Helvetica", 10)
            c.drawString(margin + 10, y, f"Location: {self.current_location}")
            y -= 12
            c.drawString(margin + 10, y, f"ISP: {self.current_isp}")
            y -= 12
            c.drawString(margin + 10, y, f"Primary DNS: {self.current_dns}")
            y -= 20

            # Section: Latency & Service Latency
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y, "Latency Information:")
            y -= 15
            c.setFont("Helvetica", 10)
            latency = self.current_latency
            c.drawString(margin + 10, y, f"Ping: {latency.get('ping', '-'):.1f} ms" if latency.get('ping') else "Ping: -")
            y -= 12
            c.drawString(margin + 10, y, f"Jitter: {latency.get('jitter', '-'):.1f} ms" if latency.get('jitter') else "Jitter: -")
            y -= 15
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y, "Service Latency:")
            y -= 15
            c.setFont("Helvetica", 10)
            for service, latency_val in self.current_service_latency.items():
                c.drawString(margin + 10, y, f"{service}: {latency_val}")
                y -= 12
                if y < margin:
                    c.showPage()
                    y = height - margin
            y -= 20

            # Section: Channel Congestion Analysis
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y, "Channel Congestion Analysis:")
            y -= 15
            c.setFont("Helvetica", 10)
            congestion, hidden_count = self.perform_channel_congestion_analysis()
            for ch, count in sorted(congestion.items()):
                c.drawString(margin + 10, y, f"Channel {ch}: {count} network(s)")
                y -= 12
                if y < margin:
                    c.showPage()
                    y = height - margin
            c.drawString(margin + 10, y, f"Hidden Networks Detected: {hidden_count}")
            y -= 20

            # Section: Connected Devices
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y, "Connected Devices:")
            y -= 15
            c.setFont("Helvetica", 10)
            for record in getattr(self, "devices_list", []):
                if len(record) >= 6:
                    ip = record[1]
                    mac = record[3]
                    dev_name = record[5]
                    if dev_name.lower() == "unknown" or not dev_name.strip():
                        dev_name = lookup_vendor(mac)
                    c.drawString(margin + 10, y, f"IP: {ip} | MAC: {mac} | Name: {dev_name}")
                    y -= 12
                    if y < margin:
                        c.showPage()
                        y = height - margin
            y -= 20

            # Section: Network Traffic Logs (Last 10 entries)
            c.setFont("Helvetica-Bold", 12)
            c.drawString(margin, y, "Network Traffic Logs (Last 10 entries):")
            y -= 15
            c.setFont("Helvetica", 10)
            if os.path.exists(self.traffic_log_file):
                with open(self.traffic_log_file, "r") as f:
                    lines = f.readlines()
                last_entries = lines[-10:] if len(lines) >= 10 else lines
                for line in last_entries:
                    c.drawString(margin + 10, y, line.strip())
                    y -= 12
                    if y < margin:
                        c.showPage()
                        y = height - margin
            else:
                c.drawString(margin + 10, y, "No traffic data available.")
            c.showPage()
            c.save()
            messagebox.showinfo("PDF Report", f"Report saved as {pdf_file}")
        except Exception as e:
            messagebox.showerror("PDF Report", f"Error generating PDF report: {e}")

    # ----- Advanced Window Feature -----
    def open_advanced_window(self):
        if getattr(self, "advanced_window", None) is not None:
            if self.advanced_window.winfo_exists():
                self.advanced_window.lift()
                return
                
        self.advanced_window = tk.Toplevel(self.root)
        self.advanced_window.title("Advanced Network Analyzer (Live)")
        self.advanced_window.geometry("1000x600")
        
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - 500
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - 300
        self.advanced_window.geometry(f"+{x}+{y}")
        
        self._last_proto = None
        self._last_talkers = None
        self._last_adv_anoms = None
        self.adv_rate_history = []
        self.adv_rate_timestamps = []
        self.adv_start_time = time.time()
        
        top_frame = ttk.Frame(self.advanced_window)
        top_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        stats_frame = ttk.LabelFrame(top_frame, text="Packet Stats")
        stats_frame.pack(side='left', fill='y', padx=(0, 5))
        
        self.adv_total_packets_label = ttk.Label(stats_frame, text="Total Packets: 0\nWaiting for traffic...")
        self.adv_total_packets_label.pack(side='top', padx=10, pady=10)
        self.adv_packet_rate_label = ttk.Label(stats_frame, text="Packet Rate: 0/s")
        self.adv_packet_rate_label.pack(side='top', padx=10, pady=10)
        
        self.adv_status_label = ttk.Label(stats_frame, text="Status: Normal")
        self.adv_status_label.pack(pady=5)
        
        rate_frame = ttk.LabelFrame(top_frame, text="Packet Rate Graph")
        rate_frame.pack(side='left', fill='both', expand=True, padx=5)
        
        self.adv_fig_rate, self.adv_ax_rate = plt.subplots(figsize=(4, 3))
        self.adv_canvas_rate = FigureCanvasTkAgg(self.adv_fig_rate, master=rate_frame)
        self.adv_canvas_rate.get_tk_widget().pack(fill='both', expand=True)
        self.adv_ax_rate.set_ylabel('Packets/sec')
        self.adv_ax_rate.grid(True, linestyle=':', alpha=0.6)
        self.adv_rate_line, = self.adv_ax_rate.plot([], [], color='cyan')
        
        dist_frame = ttk.LabelFrame(top_frame, text="Protocol Distribution")
        dist_frame.pack(side='left', fill='both', expand=True, padx=(5, 0))
        
        self.adv_fig_proto, self.adv_ax_proto = plt.subplots(figsize=(4, 3))
        self.adv_canvas_proto = FigureCanvasTkAgg(self.adv_fig_proto, master=dist_frame)
        self.adv_canvas_proto.get_tk_widget().pack(fill='both', expand=True)
        self.adv_ax_proto.set_ylabel('Count')
        
        bottom_frame = ttk.Frame(self.advanced_window)
        bottom_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        talkers_frame = ttk.LabelFrame(bottom_frame, text="Top Talkers")
        talkers_frame.pack(side='left', fill='both', expand=True, padx=(0, 5))
        self.adv_talkers_text = tk.Text(talkers_frame, height=8, state='disabled')
        self.adv_talkers_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        anomalies_frame = ttk.LabelFrame(bottom_frame, text="Anomalies")
        anomalies_frame.pack(side='left', fill='both', expand=True, padx=(5, 0))
        self.adv_anomaly_text = tk.Text(anomalies_frame, height=8, state='disabled')
        self.adv_anomaly_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        ai_frame = ttk.LabelFrame(bottom_frame, text="AI Insights Chat")
        ai_frame.pack(side='left', fill='both', expand=True, padx=(5, 0))
        
        self.adv_ai_text = tk.Text(ai_frame, height=6, wrap='word', state='disabled')
        self.adv_ai_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        input_frame = ttk.Frame(ai_frame)
        input_frame.pack(fill='x', padx=5, pady=(0, 5))
        
        self.adv_ai_entry = ttk.Entry(input_frame)
        self.adv_ai_entry.pack(side='left', fill='x', expand=True, padx=(0, 5))
        
        ttk.Button(input_frame, text="Send", command=self.send_ai_message).pack(side='right')
        
        self.adv_ai_entry.bind('<Return>', lambda e: self.send_ai_message())
        
        def on_adv_close():
            if getattr(self, 'adv_update_id', None):
                self.advanced_window.after_cancel(self.adv_update_id)
            self.advanced_window.destroy()
            self.advanced_window = None
            
        self.advanced_window.protocol("WM_DELETE_WINDOW", on_adv_close)
        
        self.update_advanced_window()

    def update_advanced_window(self):
        if getattr(self, "advanced_window", None) is None or not self.advanced_window.winfo_exists():
            return
            
        try:
            snapshot = self.analysis_engine.get_snapshot()
            anomalies = self.analysis_engine.get_anomalies()
            
            total_pkts = snapshot.get('total_packets', 0)
            rate = snapshot.get('packet_rate', 0)
            
            if total_pkts == 0:
                self.adv_total_packets_label.config(text="Total Packets: 0\nWaiting for traffic...")
            else:
                self.adv_total_packets_label.config(text=f"Total Packets: {total_pkts}")
            self.adv_packet_rate_label.config(text=f"Packet Rate: {rate}/s")
            
            status = "Normal"
            if anomalies:
                latest = anomalies[-1]
                if latest.severity == "HIGH":
                    status = "HIGH RISK"
                elif latest.severity == "MEDIUM":
                    status = "Suspicious"
            self.adv_status_label.config(text=f"Status: {status}")
            
            now_elapsed = time.time() - self.adv_start_time
            self.adv_rate_history.append(rate)
            self.adv_rate_timestamps.append(now_elapsed)
            
            if len(self.adv_rate_timestamps) > 60:
                self.adv_rate_history.pop(0)
                self.adv_rate_timestamps.pop(0)
                
            self.adv_rate_line.set_data(self.adv_rate_timestamps, self.adv_rate_history)
            self.adv_ax_rate.relim()
            self.adv_ax_rate.autoscale_view()
            self.adv_canvas_rate.draw_idle()
            
            curr_proto = snapshot.get('protocol_counts', {})
            if curr_proto != self._last_proto:
                self._last_proto = curr_proto.copy()
                self.adv_ax_proto.clear()
                if curr_proto:
                    labels = list(curr_proto.keys())
                    values = list(curr_proto.values())
                    self.adv_ax_proto.bar(labels, values, color='cornflowerblue')
                    self.adv_ax_proto.set_ylabel('Count')
                self.adv_canvas_proto.draw_idle()
                
            curr_talkers = snapshot.get('top_talkers', {})
            if curr_talkers != self._last_talkers:
                self._last_talkers = curr_talkers.copy()
                self.adv_talkers_text.configure(state='normal')
                self.adv_talkers_text.delete('1.0', tk.END)
                for ip, count in curr_talkers.items():
                    self.adv_talkers_text.insert(tk.END, f"{ip}: {count} packets\n")
                self.adv_talkers_text.configure(state='disabled')
                
            if list(anomalies) != self._last_adv_anoms:
                self._last_adv_anoms = list(anomalies)
                self.adv_anomaly_text.configure(state='normal')
                self.adv_anomaly_text.delete('1.0', tk.END)
                for a in reversed(anomalies):
                    self.adv_anomaly_text.insert(tk.END, f"[{a.timestamp}] [{a.severity}] {a.type} - {a.description}\n")
                self.adv_anomaly_text.configure(state='disabled')
            
        except Exception as e:
            print(f"Error updating advanced window: {e}")
            
        self.adv_update_id = self.advanced_window.after(500, self.update_advanced_window)

    def send_ai_message(self):
        user_input = self.adv_ai_entry.get().strip()
        if not user_input:
            return
            
        self.adv_ai_entry.delete(0, tk.END)
        
        self.adv_ai_text.configure(state='normal')
        self.adv_ai_text.insert(tk.END, f"You: {user_input}\n")
        self.adv_ai_text.configure(state='disabled')
        self.adv_ai_text.see(tk.END)
        self.ai_chat_history.append(("user", user_input))
        
        def analyze_task():
            snapshot = self.analysis_engine.get_snapshot()
            anomalies = self.analysis_engine.get_anomalies()
            result = self.network_ai.chat(user_input, snapshot, anomalies, self.ai_chat_history)
            
            self.ai_chat_history.append(("assistant", result))
            if len(self.ai_chat_history) > 10:
                self.ai_chat_history = self.ai_chat_history[-10:]
                
            def update_ui():
                if getattr(self, "advanced_window", None) and self.advanced_window.winfo_exists():
                    self.adv_ai_text.configure(state='normal')
                    self.adv_ai_text.insert(tk.END, f"AI: {result}\n\n")
                    self.adv_ai_text.configure(state='disabled')
                    self.adv_ai_text.see(tk.END)
                    
            self.root.after(0, update_ui)
            
        threading.Thread(target=analyze_task, daemon=True).start()

    # ----- DPI (Deep Packet Inspection) Feature -----
    def open_dpi_window(self):
        if sniff is None:
            messagebox.showerror("DPI Error", "Scapy is not installed. DPI feature cannot run.")
            return
    
        dpi_window = tk.Toplevel(self.root)
        dpi_window.title("Real-time Deep Packet Inspection")
        
        # Create a frame at the top for the filter dropdown.
        filter_frame = ttk.Frame(dpi_window)
        filter_frame.pack(side="top", fill="x", padx=5, pady=5)
        
        tk.Label(filter_frame, text="Filter by Protocol:").pack(side="left", padx=5)
        # Create a StringVar to hold the filter selection; default is "All"
        dpi_filter_var = tk.StringVar(value="All")
        filter_options = ["All", "IP", "TCP", "UDP", "ICMP", "ARP"]
        filter_menu = ttk.OptionMenu(filter_frame, dpi_filter_var, dpi_filter_var.get(), *filter_options)
        filter_menu.pack(side="left")
        
        # Create a Treeview for packet display.
        columns = ("no", "time", "src", "dst", "proto", "length", "info")
        tree = ttk.Treeview(dpi_window, columns=columns, show="headings")
        tree.heading("no", text="#")
        tree.heading("time", text="Time")
        tree.heading("src", text="Source")
        tree.heading("dst", text="Destination")
        tree.heading("proto", text="Protocol")
        tree.heading("length", text="Length")
        tree.heading("info", text="Info")
        tree.column("no", width=40)
        tree.column("time", width=80)
        tree.column("src", width=120)
        tree.column("dst", width=120)
        tree.column("proto", width=80)
        tree.column("length", width=60)
        tree.column("info", width=300)
        tree.pack(fill="both", expand=True)
        
        # Add a vertical scrollbar.
        scrollbar = ttk.Scrollbar(dpi_window, orient="vertical", command=tree.yview)
        scrollbar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scrollbar.set)
        
        self.dpi_packet_count = 0
        self.dpi_running = True

        def on_dpi_close():
            self.dpi_running = False
            dpi_window.destroy()

        dpi_window.protocol("WM_DELETE_WINDOW", on_dpi_close)

        def dpi_callback(pkt):
            self.packet_queue.put(pkt)

        def poll_ui_queue():
            if not self.dpi_running:
                return
            # Process up to 50 items per batch to avoid UI freeze
            count = 0
            while not self.ui_packet_queue.empty() and count < 50:
                try:
                    event = self.ui_packet_queue.get_nowait()
                    self.dpi_packet_count += 1
                    pkt_no = self.dpi_packet_count
                    
                    selected_filter = dpi_filter_var.get()
                    if selected_filter == "All" or event.protocol.upper() == selected_filter.upper():
                        tree.insert("", "end", values=(pkt_no, event.timestamp, event.src, event.dst, event.protocol, event.length, event.info))
                except queue.Empty:
                    break
                count += 1
            if self.dpi_running:
                dpi_window.after(100, poll_ui_queue)

        def run_dpi():
            try:
                sniff(prn=dpi_callback, stop_filter=lambda pkt: not self.dpi_running, store=0)
            except Exception as e:
                print(f"Scapy sniff error: {e}")

        threading.Thread(target=run_dpi, daemon=True).start()
        poll_ui_queue()


    # ----- End of DPI Feature -----

    def on_close(self):
        if self.devices_tree_after_id:
            self.root.after_cancel(self.devices_tree_after_id)
        if self.routing_table_after_id:
            self.root.after_cancel(self.routing_table_after_id)
        if self.arp_table_after_id:
            self.root.after_cancel(self.arp_table_after_id)
        if self.data_update_after_id:
            self.root.after_cancel(self.data_update_after_id)
        self.root.destroy()
        os._exit(0)

if __name__ == "__main__":
    root = tk.Tk()
    app = WiFiAnalyzerPro(root)
    root.mainloop()
