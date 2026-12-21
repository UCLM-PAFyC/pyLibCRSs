# authors:
# David Hernandez Lopez, david.hernandez@uclm.es

import os

from qgis.PyQt import QtCore, QtWidgets
from qgis.PyQt.uic import loadUi
from qgis.PyQt.QtWidgets import QDialog, QTreeWidgetItem

from . import CRSsDefines as cd
from pyLibQtTools import Tools, error_msg

class CRSsDialog(QDialog):
    """Employee dialog."""

    def __init__(self,
                 crs_tools,
                 title,
                 parent=None):
        super().__init__(parent)
        loadUi(os.path.join(os.path.dirname(__file__), 'CRSsDialog.ui'), self)
        # loadUi("tsn_core/CRSsDialog.ui", self)
        self.crs_tools = crs_tools
        self.title = title
        self.crs_geo2d_ids = []
        self.crs_geo3d_ids = []
        self.crs_ecef_ids = []
        self.crs_projected_ids = []
        self.crs_vertical_ids = []
        # self.crs_geo3d_id = cd.CRS_GEODETIC_3D_DEFAULT
        # self.crs_geo2d_id = cd.CRS_GEODETIC_2D_DEFAULT
        # self.crs_ecef_id = cd.CRS_ECEF_DEFAULT
        # self.crs_projected_id = cd.CRS_PROJECTED_DEFAULT
        # self.crs_vertical_id = cd.CRS_VERTICAL_DEFAULT
        # self.crs_geo3d_id = cd.CRS_GEODETIC_3D_CANARY_ISLANDS_DEFAULT
        # self.crs_geo2d_id = cd.CRS_GEODETIC_2D_CANARY_ISLANDS_DEFAULT
        # self.crs_ecef_id = cd.CRS_ECEF_CANARY_ISLANDS_DEFAULT
        # self.crs_projected_id = cd.CRS_PROJECTED_CANARY_ISLANDS_DEFAULT
        # self.crs_vertical_id = cd.CRS_VERTICAL_CANARY_ISLANDS_DEFAULT
        self.crs_geo3d_id = cd.CRS_GEODETIC_3D_OTL_DEFAULT
        self.crs_geo2d_id = cd.CRS_GEODETIC_2D_OTL_DEFAULT
        self.crs_ecef_id = cd.CRS_ECEF_OTL_DEFAULT
        self.crs_projected_id = cd.CRS_PROJECTED_OTL_DEFAULT
        self.crs_vertical_id = cd.CRS_VERTICAL_OTL_DEFAULT
        self.active_crs_line_edit_widget = None
        self.is_accepted = False
        self.initialize(title)

    def accept(self):
        crs_geo2d_id = self.crsGeodetic2DLineEdit.text()
        if not crs_geo2d_id:
            str_error = ('Select Geodetic 2D CRS')
            Tools.error_msg(str_error)
            return
        crs_geo3d_id = self.crsGeodetic3DLineEdit.text()
        if not crs_geo3d_id:
            str_error = ('Select Geodetic 3D CRS')
            Tools.error_msg(str_error)
            return
        crs_geo3d_id = self.crsGeodetic3DLineEdit.text()
        if not crs_geo3d_id:
            str_error = ('Select Geodetic 3D CRS')
            Tools.error_msg(str_error)
            return
        crs_ecef_id = self.crsECEFLineEdit.text()
        if not crs_ecef_id:
            str_error = ('Select ECEF CRS')
            Tools.error_msg(str_error)
            return
        crs_projected_id = self.crsProjectedLineEdit.text()
        if not crs_projected_id:
            str_error = ('Select Projected CRS')
            Tools.error_msg(str_error)
            return
        crs_vertical_id = self.crsVerticalLineEdit.text()
        if not crs_vertical_id:
            str_error = ('Select Vertical CRS')
            Tools.error_msg(str_error)
            return
        self.crs_geo2d_id = crs_geo2d_id
        self.crs_geo3d_id = crs_geo3d_id
        self.crs_ecef_id = crs_ecef_id
        self.crs_projected_id = crs_projected_id
        self.crs_vertical_id = crs_vertical_id
        # epsg_crs_prefix = cd.EPSG_TAG + ':'
        # crs_2d_epsg_code = int(crs_projected_id.replace(epsg_crs_prefix, ''))
        # self.crs_id = epsg_crs_prefix + str(crs_2d_epsg_code)
        # if crs_vertical_id != cd.VERTICAL_ELLIPSOID_TAG:
        #     crs_vertical_epsg_code = int(crs_vertical_id.replace(epsg_crs_prefix, ''))
        #     self.crs_id += ('+' + str(crs_vertical_epsg_code))
        self.is_accepted = True
        super().accept()

    def get_is_accepted(self):
        return self.is_accepted

    def initialize(self, title):
        if self.crs_geo2d_id is not None:
            self.crsGeodetic2DLineEdit.setText(self.crs_geo2d_id)
        if self.crs_geo3d_id is not None:
            self.crsGeodetic3DLineEdit.setText(self.crs_geo3d_id)
        if self.crs_ecef_id is not None:
            self.crsECEFLineEdit.setText(self.crs_ecef_id)
        if self.crs_projected_id is not None:
            self.crsProjectedLineEdit.setText(self.crs_projected_id)
        if self.crs_vertical_id is not None:
            self.crsVerticalLineEdit.setText(self.crs_vertical_id)
        self.setWindowTitle(title)
        self.crs_geo2d_ids = self.crs_tools.get_crs_geo2d_ids()
        self.crs_geo3d_ids = self.crs_tools.get_crs_geo3d_ids()
        self.crs_ecef_ids = self.crs_tools.get_crs_ecef_ids()
        self.crs_projected_ids = self.crs_tools.get_crs_projected_ids()
        self.crs_vertical_ids = self.crs_tools.get_crs_vertical_ids()
        self.crsSearchTextLineEdit.cursorPositionChanged.connect(self.crsSearchTextChanged)

        self.crsTreeWidget.clear()
        self.crsTextEdit.clear()
        self.crsTreeWidget.setColumnCount(1)
        # self.crsTreeWidget.header().hide()
        item_header = self.crsTreeWidget.headerItem()
        item_header.setText(0, 'Select CRS by type')
        self.crs_geodetic_2d_item = QTreeWidgetItem(self.crsTreeWidget)
        self.crs_geodetic_2d_item.setText(0, cd.CRS_GEODETIC_2D_LABEL)
        self.crs_geodetic_2d_item.setFlags(self.crs_geodetic_2d_item.flags() & ~QtCore.Qt.ItemIsEditable
                                           & ~QtCore.Qt.ItemIsSelectable)
        for crs_id in self.crs_geo2d_ids:
            str_error, crs_summary = self.crs_tools.get_crs_summary(crs_id)
            if str_error:
                str_error = ('Getting summary for CRS: {}, error:\n{}'.format(crs_id, str_error))
                error_msg(str_error)
                return
            item = QTreeWidgetItem(self.crs_geodetic_2d_item)
            item.setText(0, crs_summary)
        self.crs_geodetic_3d_item = QTreeWidgetItem(self.crsTreeWidget)
        self.crs_geodetic_3d_item.setText(0, cd.CRS_GEODETIC_3D_LABEL)
        self.crs_geodetic_3d_item.setFlags(self.crs_geodetic_3d_item.flags() & ~QtCore.Qt.ItemIsEditable
                                           & ~QtCore.Qt.ItemIsSelectable)
        for crs_id in self.crs_geo3d_ids:
            str_error, crs_summary = self.crs_tools.get_crs_summary(crs_id)
            if str_error:
                str_error = ('Getting summary for CRS: {}, error:\n{}'.format(crs_id, str_error))
                error_msg(str_error)
                return
            item = QTreeWidgetItem(self.crs_geodetic_3d_item)
            item.setText(0, crs_summary)
        self.crs_ecef_item = QTreeWidgetItem(self.crsTreeWidget)
        self.crs_ecef_item.setText(0, cd.CRS_ECEF_LABEL)
        self.crs_ecef_item.setFlags(self.crs_ecef_item.flags() & ~QtCore.Qt.ItemIsEditable
                                    & ~QtCore.Qt.ItemIsSelectable)
        for crs_id in self.crs_ecef_ids:
            str_error, crs_summary = self.crs_tools.get_crs_summary(crs_id)
            if str_error:
                str_error = ('Getting summary for CRS: {}, error:\n{}'.format(crs_id, str_error))
                error_msg(str_error)
                return
            item = QTreeWidgetItem(self.crs_ecef_item)
            item.setText(0, crs_summary)
        self.crs_projected_item = QTreeWidgetItem(self.crsTreeWidget)
        self.crs_projected_item.setText(0, cd.CRS_PROJECTED_LABEL)
        self.crs_projected_item.setFlags(self.crs_projected_item.flags() & ~QtCore.Qt.ItemIsEditable
                                         & ~QtCore.Qt.ItemIsSelectable)
        for crs_id in self.crs_projected_ids:
            str_error, crs_summary = self.crs_tools.get_crs_summary(crs_id)
            if str_error:
                str_error = ('Getting summary for CRS: {}, error:\n{}'.format(crs_id, str_error))
                error_msg(str_error)
                return
            item = QTreeWidgetItem(self.crs_projected_item)
            item.setText(0, crs_summary)
        self.crs_vertical_item = QTreeWidgetItem(self.crsTreeWidget)
        self.crs_vertical_item.setText(0, cd.CRS_VERTICAL_LABEL)
        self.crs_vertical_item.setFlags(self.crs_vertical_item.flags() & ~QtCore.Qt.ItemIsEditable
                                        & ~QtCore.Qt.ItemIsSelectable)
        item = QTreeWidgetItem(self.crs_vertical_item)
        item.setText(0, cd.VERTICAL_ELLIPSOID_TAG)
        for crs_id in self.crs_vertical_ids:
            str_error, crs_summary = self.crs_tools.get_crs_summary(crs_id)
            if str_error:
                str_error = ('Getting summary for CRS: {}, error:\n{}'.format(crs_id, str_error))
                error_msg(str_error)
                return
            item = QTreeWidgetItem(self.crs_vertical_item)
            item.setText(0, crs_summary)
        self.crsTreeWidget.itemSelectionChanged.connect(self.show_crs_details)
        # self.crsSearchTextLineEdit.setText(gd.GEODETIC_2D_CRS_TEXT_DEFAULT)
        # self.update_crs_tree('')
        self.crsTreeWidget.expandAll()
        self.acceptPushButton.clicked.connect(self.accept)

    def show_crs_details(self):
        selectedItems = self.crsTreeWidget.selectedItems()
        self.crsTextEdit.clear()
        if len(selectedItems) > 0:
            selected_item = selectedItems[0]
            selected_text = selected_item.text(0)
            if selected_text == cd.VERTICAL_ELLIPSOID_TAG:
                self.crsVerticalLineEdit.setText(selected_text)
                return
            crs_id = selected_text[0: selected_text.index(',')]
            str_error, crs_info_as_dict = self.crs_tools.get_crs_info_as_text(crs_id)
            if str_error:
                str_error = ('Getting info for CRS: {}, error:\n{}'.format(crs_id, str_error))
                error_msg(str_error)
                return
            self.crsTextEdit.setText(crs_info_as_dict)
            if crs_id in self.crs_geo2d_ids:
                self.crsGeodetic2DLineEdit.setText(crs_id)
            elif crs_id in self.crs_geo3d_ids:
                self.crsGeodetic3DLineEdit.setText(crs_id)
            elif crs_id in self.crs_ecef_ids:
                self.crsECEFLineEdit.setText(crs_id)
            elif crs_id in self.crs_projected_ids:
                self.crsProjectedLineEdit.setText(crs_id)
            elif crs_id in self.crs_vertical_ids:
                self.crsVerticalLineEdit.setText(crs_id)
        return

    def crsSearchTextChanged(self):
        text = self.crsSearchTextLineEdit.text()
        self.update_crs_tree(text)
        return

    def update_crs_tree(self, text):
        if not text:
            return
        for i in range(self.crsTreeWidget.topLevelItemCount()):
            category = self.crsTreeWidget.topLevelItem(i)
            for j in range(category.childCount()):
                item = category.child(j)
                item_text = item.text(0)
                if item_text == cd.VERTICAL_ELLIPSOID_TAG:
                    item.setHidden(False)
                    continue
                if not text.lower() in item_text.lower():
                    item.setHidden(True)
                else:
                    item.setHidden(False)
