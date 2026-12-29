from __future__ import annotations

from threading import Event

from PySide6.QtCore import QThread
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QRadioButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from document_grepper.application import (
    MSG,
    current_settings_view,
    indexes,
    run_create,
    run_csv,
    run_delete,
    run_diff,
    run_rebuild,
    run_search,
)
from document_grepper.gui.dialogs import CreateIndexDialog, CsvDialog, ManageIndexDialog, SettingsDialog
from document_grepper.gui.workers import Worker
from document_grepper.search import SearchResult


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("document_grepper")
        self.resize(1100, 720)
        self._busy = False
        self._cancel = Event()
        self._thread: QThread | None = None
        self._worker: Worker | None = None
        self._last_result: SearchResult | None = None
        self._build()
        self.reload_indexes()

    def _build(self) -> None:
        root = QWidget()
        layout = QVBoxLayout(root)
        top = QHBoxLayout()
        self.index_list = QListWidget()
        self.index_list.setSelectionMode(QAbstractItemView.SingleSelection)
        self.cross_check = QCheckBox("横断検索")
        self.cross_check.toggled.connect(self._toggle_cross)
        create_btn = QPushButton("作成")
        manage_btn = QPushButton("管理")
        settings_btn = QPushButton("設定")
        create_btn.clicked.connect(self._create)
        manage_btn.clicked.connect(self._manage)
        settings_btn.clicked.connect(self._settings)
        top.addWidget(QLabel("インデックス"))
        top.addWidget(self.index_list, 1)
        top.addWidget(self.cross_check)
        top.addWidget(create_btn)
        top.addWidget(manage_btn)
        top.addWidget(settings_btn)
        layout.addLayout(top)

        mode = QHBoxLayout()
        self.normal_radio = QRadioButton("通常検索")
        self.regex_radio = QRadioButton("正規表現検索")
        self.normal_radio.setChecked(True)
        self.case_check = QCheckBox("大文字小文字を区別する")
        mode.addWidget(self.normal_radio)
        mode.addWidget(self.regex_radio)
        mode.addWidget(self.case_check)
        layout.addLayout(mode)

        layout.addWidget(QLabel("キーワード（複数行で複数キーワード）"))
        self.keyword_edit = QPlainTextEdit()
        self.keyword_edit.setFixedHeight(80)
        layout.addWidget(self.keyword_edit)

        actions = QHBoxLayout()
        self.search_btn = QPushButton("検索")
        self.cancel_btn = QPushButton("中断")
        self.csv_btn = QPushButton("CSV 出力")
        self.diff_btn = QPushButton("差分更新")
        self.rebuild_btn = QPushButton("全件再構築")
        self.search_btn.clicked.connect(self._search)
        self.cancel_btn.clicked.connect(self._cancel_work)
        self.csv_btn.clicked.connect(self._csv)
        self.diff_btn.clicked.connect(self._diff)
        self.rebuild_btn.clicked.connect(self._rebuild)
        for btn in (self.search_btn, self.cancel_btn, self.csv_btn, self.diff_btn, self.rebuild_btn):
            actions.addWidget(btn)
        layout.addLayout(actions)

        note1 = QLabel(MSG["MSG-001"])
        note1.setObjectName("note")
        note2 = QLabel(MSG["MSG-002"])
        note2.setObjectName("note")
        layout.addWidget(note1)
        layout.addWidget(note2)

        self.progress_label = QLabel("進捗: 待機中")
        self.count_label = QLabel("エラー・未解析件数: 0")
        self.exclude_label = QLabel("除外件数は管理画面で確認")
        layout.addWidget(self.progress_label)
        layout.addWidget(self.count_label)
        layout.addWidget(self.exclude_label)
        self.status_label = QLabel("")
        layout.addWidget(self.status_label)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["種別", "インデックス", "ファイル", "位置", "一致文字列"])
        self.table.horizontalHeader().setStretchLastSection(True)
        layout.addWidget(self.table, 1)
        self.setCentralWidget(root)
        self._set_busy(False)

    def _toggle_cross(self, checked: bool) -> None:
        self.index_list.setSelectionMode(
            QAbstractItemView.MultiSelection if checked else QAbstractItemView.SingleSelection
        )
        self.cross_check.setEnabled(self.index_list.count() >= 2 and not self._busy)

    def reload_indexes(self) -> None:
        selected = set(self.selected_index_ids())
        last = current_settings_view()["last_index_ids"]
        self.index_list.clear()
        for info in indexes():
            item = QListWidgetItem(info.name)
            item.setData(256, info.index_id)
            self.index_list.addItem(item)
            if info.index_id in selected or (not selected and info.index_id in last):
                item.setSelected(True)
        self.cross_check.setEnabled(self.index_list.count() >= 2 and not self._busy)
        self._refresh_enable()

    def selected_index_ids(self) -> list[str]:
        ids = []
        for item in self.index_list.selectedItems():
            ids.append(item.data(256))
        return ids

    def _set_busy(self, busy: bool) -> None:
        self._busy = busy
        self._refresh_enable()

    def _refresh_enable(self) -> None:
        idle = not self._busy
        has_index = bool(self.selected_index_ids())
        self.index_list.setEnabled(idle)
        self.cross_check.setEnabled(idle and self.index_list.count() >= 2)
        self.normal_radio.setEnabled(idle)
        self.regex_radio.setEnabled(idle)
        self.case_check.setEnabled(idle)
        self.keyword_edit.setEnabled(idle)
        self.search_btn.setEnabled(idle and has_index)
        self.diff_btn.setEnabled(idle and has_index)
        self.rebuild_btn.setEnabled(idle and has_index)
        self.csv_btn.setEnabled(idle and self._last_result is not None and self._last_result.csv_allowed)
        self.cancel_btn.setEnabled(self._busy)

    def _start_worker(self, fn) -> None:
        self._cancel = Event()
        self._set_busy(True)
        self.progress_label.setText("進捗: 処理中")
        thread = QThread()
        worker = Worker(fn, self._cancel)
        worker.moveToThread(thread)
        thread.started.connect(worker.run)
        worker.progressed.connect(self._on_progress)
        worker.finished.connect(self._on_finished)
        worker.finished.connect(thread.quit)
        thread.finished.connect(worker.deleteLater)
        self._thread = thread
        self._worker = worker
        thread.start()

    def _on_progress(self, message: str, current: int, total: int) -> None:
        self.progress_label.setText(f"進捗: {message} {current}/{total}")

    def _on_finished(self, result) -> None:
        self._set_busy(False)
        self.progress_label.setText("進捗: 待機中")
        self.reload_indexes()
        if isinstance(result, SearchResult):
            self._show_search(result)
            return
        self.status_label.setText(result.message)
        if result.payload is not None:
            self.count_label.setText(f"エラー・未解析件数: {result.payload.parse_failure_count}")
            if result.payload.parse_failure_count:
                self.status_label.setText(result.message + " " + MSG["MSG-007"])

    def _show_search(self, result: SearchResult) -> None:
        self._last_result = result
        self.table.setRowCount(0)
        if result.csv_allowed:
            for hit in result.hits:
                row = self.table.rowCount()
                self.table.insertRow(row)
                values = [hit.hit_kind, hit.index_name, hit.full_path, hit.position, hit.matched_text]
                for col, value in enumerate(values):
                    self.table.setItem(row, col, QTableWidgetItem(value))
        self.count_label.setText(f"エラー・未解析件数: {result.unparsed_count}")
        text = result.message
        if result.csv_allowed and result.unparsed_count:
            text = f"{result.message} {MSG['MSG-007']}"
        if result.status != "正常完了":
            self.table.setRowCount(0)
            if result.hits and result.status in {"中断", "タイムアウト", "部分失敗"}:
                for hit in result.hits:
                    row = self.table.rowCount()
                    self.table.insertRow(row)
                    values = [hit.hit_kind, hit.index_name, hit.full_path, hit.position, hit.matched_text]
                    for col, value in enumerate(values):
                        self.table.setItem(row, col, QTableWidgetItem(value))
        self.status_label.setText(text)
        self._refresh_enable()

    def _cancel_work(self) -> None:
        self._cancel.set()

    def _create(self) -> None:
        dialog = CreateIndexDialog(self)
        if dialog.exec() != dialog.Accepted:
            return
        name, folders, exclusions = dialog.values()

        def job(cancel, progress):
            return run_create(name, folders, exclusions, cancel=cancel, progress=progress)

        self._start_worker(job)

    def _manage(self) -> None:
        ids = self.selected_index_ids()
        if not ids:
            QMessageBox.information(self, "管理", "インデックスを選択してください。")
            return
        dialog = ManageIndexDialog(ids[0], self)
        if dialog.exec() != dialog.Accepted or not dialog.action:
            self.reload_indexes()
            return
        action = dialog.action
        index_id = ids[0]
        if action == "delete":
            result = run_delete(index_id)
            self.status_label.setText(result.message)
            self.reload_indexes()
            return
        if action == "diff":
            self._start_worker(lambda cancel, progress: run_diff(index_id, cancel=cancel, progress=progress))
            return
        if action == "rebuild":
            self._start_worker(lambda cancel, progress: run_rebuild(index_id, cancel=cancel, progress=progress))

    def _settings(self) -> None:
        SettingsDialog(self).exec()

    def _search(self) -> None:
        ids = self.selected_index_ids()
        keywords = self.keyword_edit.toPlainText()
        regex = self.regex_radio.isChecked()
        case_sensitive = self.case_check.isChecked()
        self._last_result = None
        self._start_worker(
            lambda cancel, progress: run_search(ids, keywords, regex, case_sensitive, cancel=cancel)
        )

    def _csv(self) -> None:
        if self._last_result is None or not self._last_result.csv_allowed:
            return
        dialog = CsvDialog(self._last_result, self)
        if dialog.exec() != dialog.Accepted:
            return
        result = run_csv(self._last_result, dialog.options(), dialog.dest())
        self.status_label.setText(result.message)

    def _diff(self) -> None:
        ids = self.selected_index_ids()
        if not ids:
            return
        index_id = ids[0]
        self._start_worker(lambda cancel, progress: run_diff(index_id, cancel=cancel, progress=progress))

    def _rebuild(self) -> None:
        ids = self.selected_index_ids()
        if not ids:
            return
        if QMessageBox.question(self, "確認", MSG["MSG-010"]) != QMessageBox.Yes:
            return
        index_id = ids[0]
        self._start_worker(lambda cancel, progress: run_rebuild(index_id, cancel=cancel, progress=progress))
