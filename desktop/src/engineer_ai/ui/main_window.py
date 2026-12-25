import json
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QListWidget,
    QListWidgetItem, QLineEdit, QComboBox, QTextEdit, QMessageBox, QDialog, QFormLayout,
    QDialogButtonBox, QFileDialog, QSplitter, QGroupBox
)
from engineer_ai.application.reporting import export_project_html

TEXT = {
    "en": {"title":"ENGINEER AI | Engineering Workspace", "projects":"Projects", "new":"New project",
           "save":"Save engineering record", "export":"Export project report", "record":"Engineering record",
           "discipline":"Discipline", "calc_title":"Record title", "inputs":"Inputs (JSON)",
           "assumptions":"Assumptions / basis", "results":"Results / notes", "select":"Select a project",
           "saved":"Record saved.", "required":"Project code and name are required.", "invalid":"Inputs must be valid JSON."},
    "km": {"title":"ENGINEER AI | កន្លែងធ្វើការវិស្វកម្ម", "projects":"គម្រោង", "new":"បង្កើតគម្រោង",
           "save":"រក្សាទុកកំណត់ត្រាវិស្វកម្ម", "export":"នាំចេញរបាយការណ៍គម្រោង", "record":"កំណត់ត្រាវិស្វកម្ម",
           "discipline":"ជំនាញ", "calc_title":"ចំណងជើងកំណត់ត្រា", "inputs":"ទិន្នន័យបញ្ចូល (JSON)",
           "assumptions":"សន្មត / មូលដ្ឋានរចនា", "results":"លទ្ធផល / កំណត់សម្គាល់", "select":"ជ្រើសរើសគម្រោង",
           "saved":"បានរក្សាទុកកំណត់ត្រា។", "required":"ត្រូវបញ្ចូលលេខកូដ និងឈ្មោះគម្រោង។", "invalid":"ទិន្នន័យបញ្ចូលត្រូវតែជា JSON ត្រឹមត្រូវ។"}
}

class ProjectDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New project / បង្កើតគម្រោង")
        form = QFormLayout(self)
        self.code, self.name = QLineEdit(), QLineEdit()
        self.client, self.location = QLineEdit(), QLineEdit()
        self.basis = QComboBox(); self.basis.addItems(["ACI + Eurocode", "ACI", "Eurocode"])
        form.addRow("Project code / លេខកូដ", self.code)
        form.addRow("Project name / ឈ្មោះគម្រោង", self.name)
        form.addRow("Client / អតិថិជន", self.client)
        form.addRow("Location / ទីតាំង", self.location)
        form.addRow("Design basis / ស្តង់ដារ", self.basis)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept); buttons.rejected.connect(self.reject); form.addRow(buttons)

class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__(); self.db = db; self.lang = "en"; self.current_project = None
        self.setMinimumSize(1050, 700); self.build_ui(); self.retranslate(); self.refresh_projects()

    def build_ui(self):
        root = QWidget(); layout = QVBoxLayout(root)
        header = QHBoxLayout(); self.heading = QLabel(); self.heading.setStyleSheet("font-size:22px;font-weight:700;color:#17456b")
        self.lang_btn = QPushButton("ខ្មែរ / English"); self.lang_btn.clicked.connect(self.toggle_language)
        header.addWidget(self.heading); header.addStretch(); header.addWidget(self.lang_btn); layout.addLayout(header)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget(); ll = QVBoxLayout(left); self.project_label = QLabel(); ll.addWidget(self.project_label)
        self.project_list = QListWidget(); self.project_list.currentItemChanged.connect(self.select_project); ll.addWidget(self.project_list)
        self.new_btn = QPushButton(); self.new_btn.clicked.connect(self.new_project); ll.addWidget(self.new_btn)
        right = QWidget(); rl = QVBoxLayout(right); self.project_info = QLabel("Select a project"); self.project_info.setWordWrap(True); rl.addWidget(self.project_info)
        group = QGroupBox(); form = QFormLayout(group)
        self.discipline = QComboBox(); self.discipline.addItems(["Structural", "Geotechnical", "BIM", "Other"])
        self.record_title = QLineEdit(); self.inputs = QTextEdit(); self.inputs.setPlainText('{\n  "units": "SI",\n  "note": "Enter source values and units explicitly"\n}')
        self.assumptions = QTextEdit(); self.results = QTextEdit()
        self.discipline_label=QLabel(); self.record_title_label=QLabel(); self.inputs_label=QLabel(); self.assumptions_label=QLabel(); self.results_label=QLabel()
        form.addRow(self.discipline_label,self.discipline); form.addRow(self.record_title_label,self.record_title)
        form.addRow(self.inputs_label,self.inputs); form.addRow(self.assumptions_label,self.assumptions); form.addRow(self.results_label,self.results)
        rl.addWidget(group)
        actions = QHBoxLayout(); self.save_btn=QPushButton(); self.save_btn.clicked.connect(self.save_record)
        self.export_btn=QPushButton(); self.export_btn.clicked.connect(self.export_report)
        actions.addWidget(self.save_btn); actions.addWidget(self.export_btn); rl.addLayout(actions)
        self.history_label=QLabel("Saved records"); rl.addWidget(self.history_label); self.history=QListWidget(); rl.addWidget(self.history)
        splitter.addWidget(left); splitter.addWidget(right); splitter.setSizes([280,770]); layout.addWidget(splitter)
        self.setCentralWidget(root)

    def retranslate(self):
        t=TEXT[self.lang]; self.setWindowTitle(t["title"]); self.heading.setText("ENGINEER AI")
        self.project_label.setText(t["projects"]); self.new_btn.setText(t["new"]); self.save_btn.setText(t["save"])
        self.export_btn.setText(t["export"]); self.discipline_label.setText(t["discipline"])
        self.record_title_label.setText(t["calc_title"]); self.inputs_label.setText(t["inputs"])
        self.assumptions_label.setText(t["assumptions"]); self.results_label.setText(t["results"])
        self.history_label.setText("Saved records / កំណត់ត្រាដែលបានរក្សាទុក")

    def toggle_language(self): self.lang="km" if self.lang=="en" else "en"; self.retranslate()
    def refresh_projects(self):
        self.project_list.clear()
        for p in self.db.list_projects():
            item=QListWidgetItem(f'{p["code"]} — {p["name"]}'); item.setData(Qt.ItemDataRole.UserRole,p["id"]); self.project_list.addItem(item)

    def new_project(self):
        dialog=ProjectDialog(self)
        if dialog.exec()!=QDialog.DialogCode.Accepted: return
        if not dialog.code.text().strip() or not dialog.name.text().strip():
            QMessageBox.warning(self,"ENGINEER AI",TEXT[self.lang]["required"]); return
        try:
            self.db.create_project(dialog.code.text(),dialog.name.text(),dialog.client.text(),dialog.location.text(),dialog.basis.currentText())
        except Exception as exc:
            QMessageBox.critical(self,"Project error",str(exc)); return
        self.refresh_projects()

    def select_project(self,current,previous=None):
        if not current: return
        pid=current.data(Qt.ItemDataRole.UserRole)
        self.current_project=next((p for p in self.db.list_projects() if p["id"]==pid),None)
        p=self.current_project
        self.project_info.setText(f'<b>{p["code"]} — {p["name"]}</b><br>Client: {p["client"]}<br>Location: {p["location"]}<br>Design basis: {p["design_basis"]}')
        self.refresh_history()

    def save_record(self):
        if not self.current_project:
            QMessageBox.information(self,"ENGINEER AI",TEXT[self.lang]["select"]); return
        try: data=json.loads(self.inputs.toPlainText())
        except json.JSONDecodeError:
            QMessageBox.warning(self,"JSON",TEXT[self.lang]["invalid"]); return
        title=self.record_title.text().strip() or "Untitled engineering record"
        self.db.add_calculation(self.current_project["id"],self.discipline.currentText(),title,
            json.dumps(data,indent=2,ensure_ascii=False),self.assumptions.toPlainText(),self.results.toPlainText())
        QMessageBox.information(self,"ENGINEER AI",TEXT[self.lang]["saved"]); self.refresh_history()

    def refresh_history(self):
        self.history.clear()
        if not self.current_project: return
        for c in self.db.list_calculations(self.current_project["id"]):
            self.history.addItem(f'{c["created_at"]} | {c["discipline"]} | {c["title"]} [{c["status"]}]')

    def export_report(self):
        if not self.current_project:
            QMessageBox.information(self,"ENGINEER AI",TEXT[self.lang]["select"]); return
        path,_=QFileDialog.getSaveFileName(self,"Export project report",f'{self.current_project["code"]}_report.html',"HTML report (*.html)")
        if not path: return
        export_project_html(self.current_project,self.db.list_calculations(self.current_project["id"]),Path(path))
        QMessageBox.information(self,"ENGINEER AI","Report exported successfully.")
