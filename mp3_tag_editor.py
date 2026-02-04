# -*- coding: utf-8 -*-
"""
MP3 Tag Editor - GUI Tool für ID3-Tag Bearbeitung
Unterstützt: ID3v1 und ID3v2 Tags, Album-Cover Bilder

Benötigte Libraries:
pip install mutagen pillow
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from mutagen.mp3 import MP3
from mutagen.id3 import ID3, APIC, TXXX, TextFrame, TRCK, TPOS, COMM
from PIL import Image, ImageTk
import os
import io
import shutil

class MP3TagEditor:
    def __init__(self, root):
        self.root = root
        self.root.title("🎵 MP3 Tag Editor")
        self.root.geometry("900x700")
        self.root.configure(bg="#2d2d2d")
        
        # Style konfiguration
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", background="#4a4a4a", foreground="white", borderwidth=1)
        style.map("TButton", background=[("active", "#5a5a5a")])
        style.configure("TLabel", background="#2d2d2d", foreground="white")
        style.configure("TEntry", fieldbackground="#3d3d3d", foreground="white")
        style.configure("TCheckbutton", background="#2d2d2d", foreground="white")
        
        self.current_file = None
        self.cover_image = None
        self.cover_path = None
        self.custom_tags = {}
        
        self._create_widgets()
    
    def _create_widgets(self):
        # Main Frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header mit Dateiauswahl
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.lbl_file = ttk.Label(header_frame, text="Keine Datei ausgewählt", font=("Arial", 10))
        self.lbl_file.pack(side=tk.LEFT, padx=5)
        
        btn_open = ttk.Button(header_frame, text="📂 MP3 öffnen", command=self.load_file)
        btn_open.pack(side=tk.RIGHT, padx=5)
        
        btn_save = ttk.Button(header_frame, text="💾 Speichern", command=self.save_tags)
        btn_save.pack(side=tk.RIGHT, padx=5)
        
        # Notebook für Tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Basis-Tags
        self.tab_basic = ttk.Frame(notebook)
        notebook.add(self.tab_basic, text="📝 Basis-Informationen")
        self._create_basic_tags_tab()
        
        # Tab 2: erweiterte Tags
        self.tab_advanced = ttk.Frame(notebook)
        notebook.add(self.tab_advanced, text="🔧 Erweitert")
        self._create_advanced_tags_tab()
        
        # Tab 3: Cover-Bild
        self.tab_cover = ttk.Frame(notebook)
        notebook.add(self.tab_cover, text="🖼️ Cover-Bild")
        self._create_cover_tab()
        
        # Tab 4: Datei-Info
        self.tab_info = ttk.Frame(notebook)
        notebook.add(self.tab_info, text="ℹ️ Datei-Info")
        self._create_info_tab()
        
        # Status Bar
        self.status_var = tk.StringVar(value="Bereit")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
    
    def _create_basic_tags_tab(self):
        frame = ttk.Frame(self.tab_basic)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Felder erstellen
        fields = [
            ("Titel:", "entry_title"),
            ("Artist:", "entry_artist"),
            ("Album:", "entry_album"),
            ("Album-Artist:", "entry_album_artist"),
            ("Komponist:", "entry_composer"),
            ("Genre:", "entry_genre"),
            ("Jahr:", "entry_year"),
            ("Track-Nummer:", "entry_track"),
            ("Disc-Nummer:", "entry_disc"),
            ("Kommentar:", "entry_comment"),
        ]
        
        self.entries = {}
        
        for i, (label_text, attr_name) in enumerate(fields):
            row = i // 2
            col = i % 2
            
            container = ttk.Frame(frame)
            container.grid(row=row, column=col, padx=15, pady=8, sticky="w")
            
            ttk.Label(container, text=label_text, width=15).pack(side=tk.LEFT)
            entry = ttk.Entry(container, width=35)
            entry.pack(side=tk.LEFT, padx=5)
            self.entries[attr_name] = entry
    
    def _create_advanced_tags_tab(self):
        frame = ttk.Frame(self.tab_advanced)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Custom Tags
        ttk.Label(frame, text="Benutzerdefinierte Tags (TXXX):", font=("Arial", 11, "bold")).pack(anchor="w", pady=(0, 10))
        
        custom_frame = ttk.Frame(frame)
        custom_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(custom_frame, text="Beschreibung:", width=15).pack(side=tk.LEFT)
        self.entry_custom_desc = ttk.Entry(custom_frame, width=25)
        self.entry_custom_desc.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(custom_frame, text="Wert:", width=10).pack(side=tk.LEFT)
        self.entry_custom_value = ttk.Entry(custom_frame, width=25)
        self.entry_custom_value.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(frame, text="Hinzufügen", command=self.add_custom_tag).pack(pady=10)
        
        # Custom Tags Liste
        ttk.Label(frame, text="Vorhandene Tags:", font=("Arial", 11, "bold")).pack(anchor="w", pady=(20, 10))
        self.custom_tags_list = tk.Listbox(frame, height=10, width=70, bg="#3d3d3d", fg="white")
        self.custom_tags_list.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(frame, text="Ausgewählten Tag löschen", command=self.delete_custom_tag).pack(pady=5)
        
        # Alle Tags anzeigen
        ttk.Label(frame, text="Roh-Tags (ID3v2 Frames):", font=("Arial", 11, "bold")).pack(anchor="w", pady=(20, 10))
        self.raw_tags_text = scrolledtext.ScrolledText(frame, height=8, width=70, bg="#3d3d3d", fg="white")
        self.raw_tags_text.pack(fill=tk.X)
    
    def _create_cover_tab(self):
        frame = ttk.Frame(self.tab_cover)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Cover-Vorschau
        cover_frame = ttk.Frame(frame)
        cover_frame.pack(pady=10)
        
        self.lbl_cover_preview = ttk.Label(cover_frame, text="Kein Cover geladen", font=("Arial", 12))
        self.lbl_cover_preview.pack(padx=10, pady=10)
        
        self.cover_size = (150, 150)
        
        # Buttons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=15)
        
        ttk.Button(btn_frame, text="🖼️ Cover hinzufügen", command=self.add_cover).pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="🗑️ Cover entfernen", command=self.remove_cover).pack(side=tk.LEFT, padx=10)
        
        # Cover-Info
        ttk.Label(frame, text="Cover-Informationen:", font=("Arial", 11, "bold")).pack(anchor="w", pady=(20, 10))
        self.cover_info_text = scrolledtext.ScrolledText(frame, height=6, width=70, bg="#3d3d3d", fg="white")
        self.cover_info_text.pack(fill=tk.X)
    
    def _create_info_tab(self):
        frame = ttk.Frame(self.tab_info)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.info_text = scrolledtext.ScrolledText(frame, width=70, height=20, bg="#3d3d3d", fg="white")
        self.info_text.pack(fill=tk.BOTH, expand=True)
        
        ttk.Button(frame, text="🔄 Info aktualisieren", command=self.refresh_info).pack(pady=10)
    
    def load_file(self):
        """Öffnet eine MP3-Datei"""
        filepath = filedialog.askopenfilename(
            title="MP3-Datei auswählen",
            filetypes=[("MP3 Dateien", "*.mp3"), ("Alle Dateien", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            self.current_file = filepath
            self.lbl_file.config(text=f"📁 {os.path.basename(filepath)}")
            self.status_var.set("Lade Tags...")
            
            self._load_and_display_tags(filepath)
            self.refresh_info()
            self.status_var.set(f"Geladen: {os.path.basename(filepath)}")
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Laden der Datei:\n{str(e)}")
            self.status_var.set("Fehler beim Laden")
    
    def _load_and_display_tags(self, filepath):
        """Lädt und zeigt die Tags einer MP3-Datei an"""
        audio = MP3(filepath)
        
        # Basis-Tags laden
        tag_mapping = {
            'entry_title': 'TIT2',
            'entry_artist': 'TPE1',
            'entry_album': 'TALB',
            'entry_album_artist': 'TPE2',
            'entry_composer': 'TCOM',
            'entry_genre': 'TCON',
            'entry_year': 'TDRC',
        }
        
        for entry_attr, tag_name in tag_mapping.items():
            try:
                if tag_name in audio:
                    value = str(audio[tag_name])
                    self.entries[entry_attr].delete(0, tk.END)
                    self.entries[entry_attr].insert(0, value)
                else:
                    self.entries[entry_attr].delete(0, tk.END)
            except Exception:
                pass
        
        # Track laden
        try:
            if 'TRCK' in audio:
                value = str(audio['TRCK'])
                value = value.split('/')[0]
                self.entries['entry_track'].delete(0, tk.END)
                self.entries['entry_track'].insert(0, value)
        except Exception:
            pass
        
        # Disc laden
        try:
            if 'TPOS' in audio:
                value = str(audio['TPOS'])
                value = value.split('/')[0]
                self.entries['entry_disc'].delete(0, tk.END)
                self.entries['entry_disc'].insert(0, value)
        except Exception:
            pass
        
        # Comment laden
        try:
            if 'COMM' in audio:
                comm = audio['COMM']
                if hasattr(comm, 'text') and comm.text:
                    text = comm.text[0] if isinstance(comm.text, list) else str(comm.text)
                    self.entries['entry_comment'].delete(0, tk.END)
                    self.entries['entry_comment'].insert(0, text)
        except Exception:
            pass
        
        # Custom Tags (TXXX) laden
        self.custom_tags_list.delete(0, tk.END)
        self.custom_tags = {}
        try:
            if 'TXXX' in audio:
                for frame in audio['TXXX']:
                    desc = frame.desc
                    text = ""
                    if hasattr(frame, 'text'):
                        if isinstance(frame.text, list):
                            text = frame.text[0] if frame.text else ""
                        else:
                            text = str(frame.text)
                    self.custom_tags[desc] = text
                    self.custom_tags_list.insert(tk.END, f"{desc}: {text}")
        except Exception:
            pass
        
        # Cover-Bild laden
        self._load_cover_image(audio)
        
        # Roh-Tags anzeigen
        self.raw_tags_text.delete(1.0, tk.END)
        for key, value in audio.items():
            self.raw_tags_text.insert(tk.END, f"{key}: {value}\n")
    
    def _load_cover_image(self, audio):
        """Lädt das Cover-Bild und zeigt es an"""
        self.cover_image = None
        
        try:
            # Verschiedene APIC-Keys probieren
            apic_keys = ['APIC:', 'APIC:Cover', 'APIC:Front Cover', 'APIC:']
            apic = None
            
            for key in apic_keys:
                if key in audio:
                    apic = audio[key]
                    break
            
            if apic and hasattr(apic, 'data'):
                image_data = apic.data
                
                # Bild aus Daten erstellen
                image = Image.open(io.BytesIO(image_data))
                image.thumbnail(self.cover_size, Image.Resampling.LANCZOS)
                self.cover_image = ImageTk.PhotoImage(image)
                
                # Vorschau aktualisieren
                self.lbl_cover_preview.config(image=self.cover_image, text="")
                
                # Cover-Info anzeigen
                info = f"Cover-Typ: {apic.type}\n"
                info += f"MIME-Typ: {apic.mime}\n"
                info += f"Bildgröße: {image.size[0]}x{image.size[1]} px\n"
                info += f"Datengröße: {len(image_data)} bytes"
                self.cover_info_text.delete(1.0, tk.END)
                self.cover_info_text.insert(tk.END, info)
            else:
                self.lbl_cover_preview.config(image="", text="Kein Cover geladen")
                self.cover_info_text.delete(1.0, tk.END)
                self.cover_info_text.insert(tk.END, "Kein Cover-Bild vorhanden")
        except Exception as e:
            self.lbl_cover_preview.config(image="", text=f"Fehler beim Laden: {e}")
    
    def add_custom_tag(self):
        """Fügt einen benutzerdefinierten Tag hinzu"""
        desc = self.entry_custom_desc.get().strip()
        value = self.entry_custom_value.get().strip()
        
        if not desc or not value:
            messagebox.showwarning("Warnung", "Bitte Beschreibung und Wert eingeben!")
            return
        
        self.custom_tags[desc] = value
        self.custom_tags_list.insert(tk.END, f"{desc}: {value}")
        
        self.entry_custom_desc.delete(0, tk.END)
        self.entry_custom_value.delete(0, tk.END)
    
    def delete_custom_tag(self):
        """Löscht den ausgewählten benutzerdefinierten Tag"""
        selection = self.custom_tags_list.curselection()
        if not selection:
            messagebox.showwarning("Warnung", "Bitte einen Tag aus der Liste auswählen!")
            return
        
        index = selection[0]
        tag_text = self.custom_tags_list.get(index)
        desc = tag_text.split(":")[0].strip()
        
        del self.custom_tags[desc]
        self.custom_tags_list.delete(index)
    
    def add_cover(self):
        """Fügt ein Cover-Bild zur MP3-Datei hinzu"""
        if not self.current_file:
            messagebox.showwarning("Warnung", "Bitte zuerst eine MP3-Datei öffnen!")
            return
        
        filepath = filedialog.askopenfilename(
            title="Cover-Bild auswählen",
            filetypes=[("Bilder", "*.jpg *.jpeg *.png *.gif *.bmp"), ("Alle Dateien", "*.*")]
        )
        
        if not filepath:
            return
        
        try:
            self.cover_path = filepath
            self.status_var.set("Lade Cover-Bild...")
            
            # Bild laden für Vorschau
            image = Image.open(filepath)
            image.thumbnail(self.cover_size, Image.Resampling.LANCZOS)
            self.cover_image = ImageTk.PhotoImage(image)
            self.lbl_cover_preview.config(image=self.cover_image, text="")
            
            self.cover_info_text.delete(1.0, tk.END)
            self.cover_info_text.insert(tk.END, f"Cover-Bild ausgewählt: {os.path.basename(filepath)}\nWird beim Speichern hinzugefügt.")
            
            self.status_var.set("Cover-Bild geladen. Bitte speichern!")
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Laden des Bildes:\n{str(e)}")
            self.status_var.set("Fehler beim Laden des Covers")
    
    def remove_cover(self):
        """Entfernt das Cover-Bild aus der MP3-Datei"""
        if not self.current_file:
            messagebox.showwarning("Warnung", "Bitte zuerst eine MP3-Datei öffnen!")
            return
        
        self.cover_path = None
        self.cover_image = None
        self.lbl_cover_preview.config(image="", text="Kein Cover (wird beim Speichern entfernt)")
        self.cover_info_text.delete(1.0, tk.END)
        self.cover_info_text.insert(tk.END, "Cover wird beim Speichern entfernt!")
        self.status_var.set("Cover zum Entfernen markiert. Bitte speichern!")
    
    def save_tags(self):
        """Speichert alle Änderungen in der MP3-Datei"""
        if not self.current_file:
            messagebox.showwarning("Warnung", "Keine Datei zum Speichern ausgewählt!")
            return
        
        try:
            self.status_var.set("Speichere Tags...")
            
            # Backup erstellen
            backup_path = self.current_file + ".bak"
            shutil.copy2(self.current_file, backup_path)
            
            # MP3-Datei öffnen und Tags bearbeiten
            audio = MP3(self.current_file)
            
            # Tag-Mapping fürs Speichern
            tag_mapping = {
                'TIT2': 'entry_title',
                'TPE1': 'entry_artist',
                'TALB': 'entry_album',
                'TPE2': 'entry_album_artist',
                'TCOM': 'entry_composer',
                'TCON': 'entry_genre',
                'TDRC': 'entry_year',
            }
            
            for tag_name, entry_attr in tag_mapping.items():
                value = self.entries[entry_attr].get().strip()
                if value:
                    frame = TextFrame(tag_name, encoding=3)
                    frame = frame.fromtext(value)
                    audio[tag_name] = frame
            
            # Track speichern
            track = self.entries['entry_track'].get().strip()
            if track:
                audio['TRCK'] = TRCK(encoding=3, text=track)
            
            # Disc speichern
            disc = self.entries['entry_disc'].get().strip()
            if disc:
                audio['TPOS'] = TPOS(encoding=3, text=disc)
            
            # Comment speichern
            comment = self.entries['entry_comment'].get().strip()
            if comment:
                audio['COMM'] = COMM(encoding=3, desc='Comment', text=comment)
            
            # Custom Tags speichern
            for desc, value in self.custom_tags.items():
                audio['TXXX'] = TXXX(encoding=3, desc=desc, text=value)
            
            # Cover-Bild hinzufügen oder entfernen
            if self.cover_path:
                # Cover hinzufügen
                with open(self.cover_path, 'rb') as f:
                    image_data = f.read()
                
                mime_type = "image/jpeg"
                if self.cover_path.lower().endswith('.png'):
                    mime_type = "image/png"
                
                audio['APIC'] = APIC(
                    encoding=3,
                    mime=mime_type,
                    type=3,  # Cover (Front)
                    desc='Cover',
                    data=image_data
                )
                self.cover_info_text.delete(1.0, tk.END)
                self.cover_info_text.insert(tk.END, "Cover hinzugefügt!")
            elif self.cover_path is None and self.current_file:
                # Cover entfernen - alle APIC-Keys löschen
                keys_to_delete = [key for key in audio.keys() if key.startswith('APIC')]
                for key in keys_to_delete:
                    del audio[key]
                self.cover_info_text.delete(1.0, tk.END)
                self.cover_info_text.insert(tk.END, "Cover entfernt!")
            
            # Datei speichern
            audio.save()
            
            self.status_var.set("Tags erfolgreich gespeichert!")
            messagebox.showinfo("Erfolg", "Tags wurden erfolgreich gespeichert!\n\nBackup erstellt: " + os.path.basename(backup_path))
            
            # Cover-Pfad zurücksetzen
            self.cover_path = None
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Speichern:\n{str(e)}")
            self.status_var.set("Fehler beim Speichern")
            import traceback
            traceback.print_exc()
    
    def refresh_info(self):
        """Aktualisiert die Datei-Informationen"""
        if not self.current_file:
            return
        
        try:
            audio = MP3(self.current_file)
            
            info = f"Dateipfad: {self.current_file}\n"
            info += f"Dateiname: {os.path.basename(self.current_file)}\n"
            info += f"Dateigröße: {os.path.getsize(self.current_file):,} bytes\n\n"
            info += f"Audio-Länge: {audio.info.length:.2f} Sekunden\n"
            info += f"Bitrate: {audio.info.bitrate:,} bps\n"
            info += f"Sample-Rate: {audio.info.sample_rate:,} Hz\n\n"
            info += f"Verfügbare Tags: {len(list(audio.keys()))}\n"
            
            # Tags auflisten
            info += "\n--- Tags (Frames) ---\n"
            for key in audio.keys():
                info += f"  {key}\n"
            
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(tk.END, info)
            
        except Exception as e:
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(tk.END, f"Fehler beim Laden der Info:\n{str(e)}")


def main():
    root = tk.Tk()
    app = MP3TagEditor(root)
    root.mainloop()


if __name__ == "__main__":
    main()
