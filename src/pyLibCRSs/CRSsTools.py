# authors:
# David Hernandez Lopez, david.hernandez@uclm.es

# https://pyproj4.github.io/pyproj/stable/examples.html
# https://pyproj4.github.io/pyproj/stable/advanced_examples.html
# https://tessl.io/registry/tessl/pypi-pyproj/3.7.0/files/docs/geodesic.md
import os
import json
import math
from pathlib import Path
import ctypes
import sqlite3
import numpy as np
import shutil
from datetime import datetime
import copy
import time

from pyproj import CRS, Transformer, database, pyproj
from pyproj.enums import TransformDirection
from pyproj.exceptions import CRSError
import pyproj.datadir

from . import CRSsDefines as cd

from osgeo import gdal, osr, ogr
gdal.UseExceptions()

class GdalErrorHandler(object):
    def __init__(self):
        self.err_level = gdal.CE_None
        self.err_no = 0
        self.err_msg = ''

    def handler(self, err_level, err_no, err_msg):
        self.err_level = err_level
        self.err_no = err_no
        self.err_msg = err_msg

err = GdalErrorHandler()
gdal.PushErrorHandler(err.handler)
gdal.UseExceptions()  # Exceptions will get raised on anything >= gdal.CE_Failure
assert err.err_level == gdal.CE_None, 'the error level starts at 0'

def azimuth_plane(i_e, i_n):
    az = math.atan2(i_e, i_n)
    if az < 0:
        az = az + 2. * math.pi
    return az

class CRSsTools:
    def __init__(self):
        self.proj_version = pyproj.__version__
        self.epsg_version = pyproj.database.get_database_metadata(cd.PYPROJ_EPSG_VERSION_TAG)
        self.epsg_data_dir = pyproj.datadir.get_data_dir()
        self.epsg_db_file_path = os.path.normpath(Path(self.epsg_data_dir) / "proj.db")
        self.json_data_file_path = None
        self.geoid_metadata_by_vertical_crs_id = {}
        # self.json_data_file = None
        # self.CRSs = {}
        # self.CRSOperations = {}
        # self.CRS_geo3d_id_by_enu_id = {}
        # self.CRSOperation_by_enu_id = {}
        # self.data = {}
        # self.exists_crss_info = False
        # # self.CRSs_compound_ids = []
        # self.data["CRSs_ecef_ids"] = []
        # self.data["CRSs_geo2d_ids"] = []
        # self.data["CRSs_geo3d_ids"] = []
        # self.data["CRSs_projected_ids"] = []
        # self.data["CRSs_vertical_ids"] = []
        # self.data["CRSs_compound_ids"] = []
        # self.data["datum_by_crs_id"] = {}
        # self.data["CRSs_geo2d_ids_by_datum"] = {}
        # self.data["CRSs_geo3d_ids_by_datum"] = {}
        # self.data["CRSs_ecef_ids_by_datum"] = {}
        # self.data["CRSs_projected_ids_by_datum"] = {}
        # self.data["base_crs_id_by_crs_id"] = {}
        # self.data["CRSs_geo2d_ids_by_base_crs_id"] = {}
        # self.data["CRSs_geo3d_ids_by_base_crs_id"] = {}
        # self.data["CRSs_ecef_ids_by_base_crs_id"] = {}
        # self.data["CRSs_projected_ids_by_base_crs_id"] = {}
        # self.data["CRSs_vertical_ids_by_base_crs_id"] = {}
        # self.data['CRS_info_by_id'] = {}
        self.initialize()

    def add_local_vertical_crs(self,
                               local_vertical_crs_name,
                               south, north, west, east,
                               accuracy,
                               geoid_file_path,
                               crs_geo3d_epsg_id,
                               crs_geo2d_epsg_id,
                               do_only_one_epsg_db_backup = True):
        str_error = ''
        if not isinstance(local_vertical_crs_name, str):
            str_error = ('Local vertical crs name must be a string.')
            return str_error
        if not isinstance(south, float):
            str_error = ('South must be a float.')
            return str_error
        if not isinstance(north, float):
            str_error = ('North must be a float.')
            return str_error
        if not isinstance(west, float):
            str_error = ('West must be a float.')
            return str_error
        if not isinstance(east, float):
            str_error = ('East must be a float.')
            return str_error
        if not isinstance(geoid_file_path, str):
            str_error = ('Geoid file path must be a string.')
            return str_error
        if not os.path.exists(geoid_file_path):
            str_error = ('Not exists geoid file:\n{}'.format(geoid_file_path))
            return str_error
        if not isinstance(crs_geo3d_epsg_id, str):
            str_error = ('CRS Geo3D epsg id must be a string.')
            return str_error
        if not cd.EPSG_STRING_PREFIX in crs_geo3d_epsg_id:
            str_error = ('CRS Geo3D epsg id must be contains: {}.'.format(cd.EPSG_STRING_PREFIX))
            return str_error
        geoid_file_name = os.path.basename(geoid_file_path).split('/')[-1]
        crs_geo3d_epsg_code_str = crs_geo3d_epsg_id.replace(cd.EPSG_STRING_PREFIX, '')
        crs_geo3d_epsg_code = None
        try:
            crs_geo3d_epsg_code = int(crs_geo3d_epsg_code_str)
        except:
            str_error = ('Invalid CRS Geo3D epsg ids: {}.'.format(crs_geo3d_epsg_id))
            return str_error
        if not isinstance(crs_geo2d_epsg_id, str):
            str_error = ('CRS Geo2D epsg id must be a string.')
            return str_error
        if not cd.EPSG_STRING_PREFIX in crs_geo2d_epsg_id:
            str_error = ('CRS Geo2D epsg id must be contains: {}.'.format(cd.EPSG_STRING_PREFIX))
            return str_error
        crs_geo2d_epsg_code_str = crs_geo2d_epsg_id.replace(cd.EPSG_STRING_PREFIX, '')
        crs_geo2d_epsg_code = None
        try:
            crs_geo2d_epsg_code = int(crs_geo2d_epsg_code_str)
        except:
            str_error = ('Invalid CRS Geo2D epsg ids: {}.'.format(crs_geo2d_epsg_id))
            return str_error
        if not self.epsg_version in cd.local_vertical_crs_template_sql_by_epsg_version:
            str_error = ('There are no template SQL file for EPSG DB version: {}'.format(self.epsg_version))
            return str_error
        template_sql_file_path = cd.local_vertical_crs_template_sql_by_epsg_version[self.epsg_version]
        if not os.path.exists(template_sql_file_path):
            str_error = ('Not exists template SQL file:\n{}'.format(template_sql_file_path))
            return str_error
        if not self.epsg_version in cd.local_vertical_crs_template_sql_tags_by_epsg_version:
            str_error = ('There are no tags to replace in template SQL file for EPSG DB version: {}'
                         .format(self.epsg_version))
            return str_error
        auxiliar_epsg_db_file_path = os.path.normcase(os.path.join(os.path.dirname(__file__), 'proj_aux.db'))
        if os.path.exists(auxiliar_epsg_db_file_path):
            os.remove(auxiliar_epsg_db_file_path)
            if os.path.exists(auxiliar_epsg_db_file_path):
                str_error = ('Error removing auxiliar PROJ database:\n{}'.format(auxiliar_epsg_db_file_path))
                return str_error
        shutil.copyfile(self.epsg_db_file_path, auxiliar_epsg_db_file_path)
        if not os.path.exists(auxiliar_epsg_db_file_path):
            str_error = ('Error copying auxiliar PROJ database:\n{}'.format(auxiliar_epsg_db_file_path))
            return str_error
        # original backup
        epsg_db_original_file_path = os.path.normcase(self.epsg_data_dir + '/' + Path(self.epsg_db_file_path).stem
                                                      + '_original' + Path(self.epsg_db_file_path).suffix)
        if not os.path.exists(epsg_db_original_file_path):
            command = ("copy \"{}\" \"{}\"".format(self.epsg_db_file_path, epsg_db_original_file_path))  # Replace with your command
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f"/c {command}", None
                                                , 0)  # 1 = SW_SHOWNORMAL (shows window), 0 = SW_HIDE (hides window)
            time.sleep(1)
            if not os.path.exists(epsg_db_original_file_path):
                str_error = ('Error making original backup PROJ database:\n{}'.format(epsg_db_original_file_path))
                return str_error
        epsg_db_backup_file_path = None
        if do_only_one_epsg_db_backup:
            epsg_db_backup_file_path = os.path.normcase(self.epsg_data_dir + '/' + Path(self.epsg_db_file_path).stem
                                                        + '_backup' + Path(self.epsg_db_file_path).suffix)
        else:
            datetime_str = datetime.now().strftime("_%Y%m%d_%H%M%S")
            epsg_db_backup_file_path = os.path.normcase(self.epsg_data_dir + '/' + Path(self.epsg_db_file_path).stem
                                                        + datetime_str + Path(self.epsg_db_file_path).suffix)
        if not os.path.exists(epsg_db_backup_file_path):
            command = ("copy \"{}\" \"{}\"".format(self.epsg_db_file_path, epsg_db_backup_file_path))  # Replace with your command
            ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f"/c {command}", None
                                                , 0)  # 1 = SW_SHOWNORMAL (shows window), 0 = SW_HIDE (hides window)
            time.sleep(1)
            if not os.path.exists(epsg_db_backup_file_path):
                str_error = ('Error making backup PROJ database:\n{}'.format(epsg_db_backup_file_path))
                return str_error
        template_sql = None
        try:
            with open(template_sql_file_path, mode="r", encoding="ascii") as file:
                template_sql = file.read()
        except FileNotFoundError:
            str_error = (f"Error: The file '{template_sql_file_path}' was not found.")
            return str_error
        except UnicodeDecodeError as e:
            str_error = (f"Error: The file contains non-ASCII characters ({e}).")
            return str_error
        except PermissionError:
            str_error = (f"Error: Permission denied to read '{template_sql_file_path}'.")
            return str_error
        except Exception as e:
            str_error = (f"An unexpected error occurred: {e}")
            return str_error
        db_cursor = None
        try:
            with sqlite3.connect(auxiliar_epsg_db_file_path) as conn:
                db_cursor = conn.cursor()
        except sqlite3.Error as e:
            str_error = ('Database error:\n{}'.format(e))
            return str_error
        template_sql_tags = copy.deepcopy(cd.local_vertical_crs_template_sql_tags_by_epsg_version[self.epsg_version])
        for tag in template_sql_tags:
            sql = template_sql_tags[tag]['sql_get_value']
            if sql is None:
                continue
            try:
                db_cursor.execute(sql)
            except sqlite3.Error as e:
                str_error = ('Executing sql:\n{}\nDatabase error:\n{}'.format(sql, e))
                return str_error
            rows = db_cursor.fetchall()  # También puedes usar fetchone() o iterar sobre cursor
            value = rows[0][0]
            if value is not None:
                value = str(int(value) + 1)
                template_sql_tags[tag]['value'] = value
        for tag in template_sql_tags:
            value = template_sql_tags[tag]['value']
            if value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_AUTH_NAME_TAG:
                value = cd.EPSG_DB_LVCRS_TAG
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_NAME_TAG:
                value = local_vertical_crs_name
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_DATE_TAG:
                value = datetime.now().strftime("%Y-%m-%d")
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LAT_TAG:
                value = ('{:.9f}'.format(south))
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LAT_TAG:
                value = ('{:.9f}'.format(north))
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LON_TAG:
                value = ('{:.9f}'.format(west))
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LON_TAG:
                value = ('{:.9f}'.format(east))
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_ACCURACY_TAG:
                value = ('{:.3f}'.format(accuracy))
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEOID_FILE_NAME_TAG:
                value = geoid_file_name
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO3D_EPSG_CODE_TAG:
                value = str(crs_geo3d_epsg_code)
            elif value is None and tag == cd.EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO2D_EPSG_CODE_TAG:
                value = str(crs_geo2d_epsg_code)
            template_sql = template_sql.replace(tag, value)
        try:
            db_cursor.executescript(template_sql)
        except sqlite3.Error as e:
            str_error = ('Executing sql:\n{}\nDatabase error:\n{}'.format(template_sql, e))
            return str_error
        try:
            conn.commit()
        except sqlite3.Error as e:
            str_error = ('Commiting sql:\n{}\nDatabase error:\n{}'.format(template_sql, e))
            return str_error
        try:
            conn.close()
        except sqlite3.Error as e:
            str_error = ('Closing database error:\n{}'.format(e))
            return str_error
        # copy geoid file to epsg database path
        geoid_file_name = os.path.basename(geoid_file_path).split('/')[-1]
        target_geoid_file_path = os.path.normpath(Path(self.epsg_data_dir) / geoid_file_name)
        command = ("copy \"{}\" \"{}\"".format(geoid_file_path, target_geoid_file_path))  # Replace with your command
        ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f"/c {command}", None
                                            , 0)  # 1 = SW_SHOWNORMAL (shows window), 0 = SW_HIDE (hides window)
        time.sleep(1)
        if not os.path.exists(target_geoid_file_path):
            str_error = ('Error copying geoid file:\n{}'.format(target_geoid_file_path))
            return str_error
        # copy modified epsg database
        command = ("copy \"{}\" \"{}\"".format(auxiliar_epsg_db_file_path, self.epsg_db_file_path))  # Replace with your command
        ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f"/c {command}", None
                                            , 0)  # 1 = SW_SHOWNORMAL (shows window), 0 = SW_HIDE (hides window)
        time.sleep(1)
        if not os.path.exists(self.epsg_db_file_path):
            str_error = ('Error copying modified EPSG database file:\n{}'.format(self.epsg_db_file_path))
            return str_error
        if os.path.exists(self.json_data_file_path):
            os.remove(self.json_data_file_path)
            if os.path.exists(self.json_data_file_path):
                str_error = ("Error removing file:\n{}".format(self.json_data_file_path))
                return str_error
        # try:
        #     self.initialize()
        # except Exception as e:
        #     str_error = ("Error initializing CRSsTools:\n{e}")
        return str_error

    def arc_to_chord_correction(self,
                                crs_id_geo2d,
                                crs_id_projected,
                                source_point,
                                target_point): # geodetic_azimuth - projection_azimuth
        str_error = ''
        arc_to_chord = 0.
        str_aux_error, is_source_geographic = self.is_geographic(crs_id_geo2d)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.arc_to_chord_correction.__name__
            str_error += ("\nGetting CRS: {} is geographic, error:\n{}".format(crs_id_geo2d, str_aux_error))
            return str_error, arc_to_chord
        str_aux_error, is_target_projected = self.is_projected(crs_id_projected)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.arc_to_chord_correction.__name__
            str_error += ("\nGetting CRS: {} is projected, error:\n{}".format(crs_id_projected, str_aux_error))
            return str_error, arc_to_chord
        crs_source = self.CRSs[crs_id_geo2d]
        if not is_source_geographic:
            if not crs_source.geodetic_crs:
                str_error = CRSsTools.__name__ + "." + self.arc_to_chord_correction.__name__
                str_error += ("\nCRS: {} must be geographic,".format(crs_id_geo2d))
                return str_error, arc_to_chord
        if is_source_geographic:
            ellipsoid = crs_source.get_geod()
        else:
            ellipsoid = crs_source.geodetic_crs.get_geod()
        lon1 = source_point[0]
        lat1 = source_point[1]
        lon2 = target_point[0]
        lat2 = target_point[1]
        str_aux_error, azimuth_rad, azimuth_backward_rad, distance = self.geodesic_line_backward(crs_id_geo2d,
                                                                                                 source_point,
                                                                                                 target_point)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.arc_to_chord_correction.__name__
            str_error += ("\nError computing geodesic line bacward:\n{}".format(str_aux_error))
            return str_error, arc_to_chord
        diff_distance = cd.ELLIPSOID_DIFFERENTIAL_DISTANCE
        str_aux_error, lon1_diff, lat1_diff = self.geodesic_line_forward(crs_id_geo2d, [lon1, lat1],
                                                                         azimuth_rad, diff_distance)
        projected_coordinates = [[lon1, lat1, 0.],[lon2, lat2, 0.], [lon1_diff, lat1_diff, 0.]]
        str_aux_error = self.operation(crs_id_geo2d, crs_id_projected, projected_coordinates)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.arc_to_chord_correction.__name__
            str_error += ('\nIn operation from CRS: {} to CRS: {}, error:\n{}'.
                          format(crs_id_geo2d, crs_id_projected, str_aux_error))
            return str_error, arc_to_chord
        x1 = projected_coordinates[0][0]
        y1 = projected_coordinates[0][1]
        x2 = projected_coordinates[1][0]
        y2 = projected_coordinates[1][1]
        x1_diff = projected_coordinates[2][0]
        y1_diff = projected_coordinates[2][1]
        azi_arc = azimuth_plane(x1_diff-x1, y1_diff-y1)
        azi_chord = azimuth_plane(x2-x1, y2-y1)
        arc_to_chord = azi_arc - azi_chord
        return str_error, arc_to_chord

    def covariance_matrix_operation(self,
                                    crs_source_id,
                                    crs_target_id,
                                    source_point,
                                    target_point,
                                    source_covariance_matrix):
        str_error = ""
        target_covariance_matrix = None
        jacobian_matrix = None
        if crs_source_id == crs_target_id:
            return str_error, target_covariance_matrix, jacobian_matrix
        str_aux_error, jacobian_matrix = self.get_jacobian(crs_source_id,
                                                           crs_target_id,
                                                           source_point,
                                                           target_point)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.covariance_matrix_operation.__name__
            str_error += ("\nGetting jacobian matrix, error:\n {}".format(str_aux_error))
            return str_error, target_covariance_matrix, jacobian_matrix
        jacobian_transpose = jacobian_matrix.transpose()
        target_covariance_matrix = np.matmul(source_covariance_matrix, jacobian_matrix.transpose())
        target_covariance_matrix = np.matmul(jacobian_matrix, target_covariance_matrix)
        return str_error, target_covariance_matrix, jacobian_matrix

    # def get_crs_compound_ids(self):
    #     if not self.set_crss_info:
    #         self.set_crss_info()
    #     return self.data["CRSs_ecef_ids"]
    #     # if len(self.CRSs_compound_ids) > 0:
    #     #     return self.CRSs_compound_ids
    #     # crs_info_list = database.query_crs_info(auth_name='EPSG',
    #     #                                         pj_types="COMPOUND_CRS")
    #     # crs_list = ["EPSG:" + info[1] for info in crs_info_list]
    #     # self.CRSs_compound_ids = sorted(crs_list)
    #     # return self.CRSs_compound_ids

    def geodesic_line_backward(self,
                               crs_id_geo2d,
                               source_point,
                               target_point): # geodetic_azimuth - projection_azimuth
        str_error = ''
        azimuth = 0
        back_azimuth = 0
        distance = 0
        str_aux_error, is_geographic = self.is_geographic(crs_id_geo2d)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.geodesic_line_backward.__name__
            str_error += ("\nGetting CRS: {} is geographic, error:\n{}".format(crs_id_geo2d, str_aux_error))
            return str_error, azimuth, back_azimuth, distance
        crs = self.CRSs[crs_id_geo2d]
        if not is_geographic:
            if not crs.geodetic_crs:
                str_error = CRSsTools.__name__ + "." + self.geodesic_line_backward.__name__
                str_error += ("\nCRS: {} must be geographic,".format(crs_id_geo2d))
                return str_error, azimuth, back_azimuth, distance
        if is_geographic:
            ellipsoid = crs.get_geod()
        else:
            ellipsoid = crs.geodetic_crs.get_geod()
        lon1 = source_point[0]
        lat1 = source_point[1]
        lon2 = target_point[0]
        lat2 = target_point[1]
        azimuth, back_azimuth, distance = ellipsoid.inv(lon1, lat1, lon2, lat2, return_back_azimuth=True)
        azimuth = azimuth * math.pi / 180
        back_azimuth = back_azimuth * math.pi / 180
        if azimuth < 0:
            azimuth = azimuth + 2.0 * math.pi
        if back_azimuth < 0:
            back_azimuth = back_azimuth + 2.0 * math.pi
        return str_error, azimuth, back_azimuth, distance

    def geodesic_line_forward(self,
                              crs_id_geo2d,
                              source_point,
                              azimuth, # radians
                              distance): # geodetic_azimuth - projection_azimuth
        str_error = ''
        lon2 = None
        lat2 = None
        str_aux_error, is_geographic = self.is_geographic(crs_id_geo2d)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.geodesic_line_forward.__name__
            str_error += ("\nGetting CRS: {} is geographic, error:\n{}".format(crs_id_geo2d, str_aux_error))
            return str_error, lon2, lat2
        crs = self.CRSs[crs_id_geo2d]
        if not is_geographic:
            if not crs.geodetic_crs:
                str_error = CRSsTools.__name__ + "." + self.geodesic_line_forward.__name__
                str_error += ("\nCRS: {} must be geographic,".format(crs_id_geo2d))
                return str_error, lon2, lat2
        if is_geographic:
            ellipsoid = crs.get_geod()
        else:
            ellipsoid = crs.geodetic_crs.get_geod()
        lon1 = source_point[0]
        lat1 = source_point[1]
        azimuth = azimuth * 180. / math.pi
        lon2, lat2, azimuth_backward = ellipsoid.fwd(lon1, lat1, azimuth, distance)
        return str_error, lon2, lat2

    def get_compound_crs_from_json(self,
                                   crs_as_dict):
        str_error = ''
        epsg_code = cd.NO_EPSG_CODE
        vertical_epsg_code = cd.NO_EPSG_CODE
        crs_id = ''
        if not isinstance(crs_as_dict, dict):
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nArgument must be a dict and is: {}".format(str(type(crs_as_dict))))
            return str_error, crs_id, epsg_code, vertical_epsg_code
        if not cd.GDAL_CRS_AS_JSON_SCHEMA_TAG in crs_as_dict:
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nNo: {} in json:\n{}".format(cd.GDAL_CRS_AS_JSON_SCHEMA_TAG, crs_as_dict))
            return str_error, crs_id, epsg_code, vertical_epsg_code
        schema =  crs_as_dict[cd.GDAL_CRS_AS_JSON_SCHEMA_TAG]
        if not cd.GDAL_CRS_AS_JSON_COMPONENTS_TAG in crs_as_dict:
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nNo: {} in json:\n{}".format(cd.GDAL_CRS_AS_JSON_COMPONENTS_TAG, crs_as_dict))
            return str_error, crs_id, epsg_code, vertical_epsg_code
        crs_components = crs_as_dict[cd.GDAL_CRS_AS_JSON_COMPONENTS_TAG]
        if not isinstance(crs_components, list):
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nCRSs components must be a list in json:\n{}".format(crs_as_dict))
            return str_error, crs_id, epsg_code, vertical_epsg_code
        if len(crs_components) != 2:
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nCRSs components must be a list of two element in json:\n{}".format(crs_as_dict))
            return str_error, crs_id, epsg_code, vertical_epsg_code
        for i in range(len(crs_components)):
            crs_component = crs_components[i]
            if not isinstance(crs_component, dict):
                str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                str_error += ("\nCRS component: {}\n must be a dict in json:\n{}".
                              format(str(i), crs_as_dict))
                return str_error, crs_id, epsg_code, vertical_epsg_code
            if not cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_TYPE_TAG in crs_component:
                str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                str_error += ("\nIn CRS component: {}\nno: {} in json:\n{}".
                              format(str(i), cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_TYPE_TAG, crs_as_dict))
                return str_error, crs_id, epsg_code, vertical_epsg_code
            crs_component_type = crs_component[cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_TYPE_TAG]
            if not cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG in crs_component:
                str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                str_error += ("\nIn CRS component: {}\nno: {} in json:\n{}".
                              format(str(i), cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG, crs_as_dict))
                return str_error, crs_id, epsg_code, vertical_epsg_code
            crs_component_id = crs_component[cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG]
            if not cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_AUTHORITY_TAG in crs_component_id:
                str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                str_error += ("\nIn CRS component: {}\nno {} in {} in json:\n{}".
                              format(str(i), cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG,
                                     cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_AUTHORITY_TAG,
                                     cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG, crs_as_dict))
                return str_error, crs_id, epsg_code, vertical_epsg_code
            crs_component_authority = crs_component_id[cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_AUTHORITY_TAG]
            if crs_component_authority.casefold() != cd.EPSG_TAG.casefold():
                str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                str_error += ("\nIn CRS component: {}\nauthority {} in {} is not {} in json:\n{}".
                              format(str(i), cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG,
                                     cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_AUTHORITY_TAG,
                                     cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG, cd.EPSG_TAG, crs_as_dict))
                return str_error, crs_id, epsg_code, vertical_epsg_code
            if not cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_CODE_TAG in crs_component_id:
                str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                str_error += ("\nIn CRS component: {}\nno {} in {}: {} in json:\n{}".
                              format(str(i), cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG,
                                     cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_CODE_TAG,
                                     cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG, crs_as_dict))
                return str_error, crs_id, epsg_code, vertical_epsg_code
            crs_component_code = crs_component_id[cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_CODE_TAG]
            if crs_component_type.casefold() == cd.GDAL_CRS_AS_JSON_COMPONENT_CRS_TYPE_VERTICAL.casefold():
                vertical_epsg_code = crs_component_code
            else:
                epsg_code = crs_component_code
        if epsg_code != cd.NO_EPSG_CODE and vertical_epsg_code != cd.NO_EPSG_CODE:
            crs_id = ("{}:{}+{}".format(cd.EPSG_TAG, str(epsg_code), str(vertical_epsg_code)))
        return str_error, crs_id, epsg_code, vertical_epsg_code

    def get_compound_epgs_codes_from_wkt(self,
                                         wkt):
        str_error = ''
        epsg_code = cd.NO_EPSG_CODE
        vertical_epsg_code = cd.NO_EPSG_CODE
        if not isinstance(wkt, str):
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nWKT must be a string an is: {}".format(str(type(wkt))))
            return str_error, epsg_code, vertical_epsg_code
        wkt = wkt.strip()
        if not wkt.startswith(cd.CRSTOOLS_COMPOUNT_WKT_TAG):
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nWKT must be start with: {}\nand is:\n{}".format(cd.CRSTOOLS_COMPOUNT_WKT_TAG), wkt)
            return str_error, epsg_code, vertical_epsg_code
        if not wkt.startswith(cd.CRSTOOLS_COMPOUNT_WKT_TAG):
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nWKT must be start with: {}\nand is:\n{}".format(cd.CRSTOOLS_COMPOUNT_WKT_TAG), wkt)
            return str_error, epsg_code, vertical_epsg_code

        return str_error, epsg_code, vertical_epsg_code

    def get_crs_geo2d_for_crs(self, crs_id):
        if '+' in crs_id:
            str_epsg_codes_compound = crs_id.replace(cd.EPSG_STRING_PREFIX, '')
            crs_epsg_codes_str = str_epsg_codes_compound.split('+')
            crs_id = cd.EPSG_STRING_PREFIX + crs_epsg_codes_str[0]
        base_crs_id = None
        if cd.ENU_TAG in crs_id:
            crs_values_str = crs_id.split(';')
            base_crs_id = crs_values_str[0].replace(cd.ENU_TAG,cd.EPSG_TAG)
        else:
            if crs_id in self.data["base_crs_id_by_crs_id"]:
                base_crs_id = self.data["base_crs_id_by_crs_id"][crs_id]
        return base_crs_id

    def get_crs_ecef_ids(self):
        return self.data["CRSs_ecef_ids"]

    def get_crs_from_id(self,
                        crs_id):
        str_error = ''
        crs = None
        if not isinstance(crs_id, str):
            str_error = CRSsTools.__name__ + "." + self.get_crs_from_id.__name__
            str_error += ("\nArgument must be a string and is: {}".format(str(type(crs_id))))
            return str_error, self.CRSs[crs_id]
        if crs_id in self.CRSs:
            return str_error, self.CRSs[crs_id]
        try:
            crs = CRS(crs_id).to_3d()
        except:
            str_error = CRSsTools.__name__ + "." + self.is_3d.__name__
            str_error += f'\nFor CRS: {crs_id}'
            str_error += f"\nError making CRS"
            return str_error, crs
        self.CRSs[crs_id] = crs
        return str_error, crs

    def get_crs_from_wkt(self, wkt):
        str_error = ''
        epsg_code = cd.NO_EPSG_CODE
        vertical_epsg_code = cd.NO_EPSG_CODE
        crs_id = ''
        if not isinstance(wkt, str):
            str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
            str_error += ("\nArgument must be a string and is: {}".format(str(type(wkt))))
            return str_error, crs_id, epsg_code, vertical_epsg_code
        try:
            crs = CRS.from_wkt(wkt)
        except CRSError as e:
            str_error = str(e)
            return str_error, crs_id, epsg_code, vertical_epsg_code
        if crs.is_compound:
            if crs.sub_crs_list[0].is_bound:
                try:
                    epsg_code = crs.sub_crs_list[0].source_crs.to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, crs_id, epsg_code, vertical_epsg_code
                if epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                    str_error += ("\nEPSG code is None for horizontal CRS in:\n{}".format(wkt))
                    return str_error, crs_id, epsg_code, vertical_epsg_code
            else:
                try:
                    epsg_code = crs.sub_crs_list[0].to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, crs_id, epsg_code, vertical_epsg_code
                if epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                    str_error += ("\nEPSG code is None for horizontal CRS in:\n{}".format(wkt))
                    return str_error, crs_id, epsg_code, vertical_epsg_code
            if crs.sub_crs_list[1].is_bound:
                try:
                    vertical_epsg_code = crs.sub_crs_list[1].source_crs.to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, crs_id, epsg_code, vertical_epsg_code
                if vertical_epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                    str_error += ("\nEPSG code is None for vertical CRS in:\n{}".format(wkt))
                    return str_error, crs_id, epsg_code, vertical_epsg_code
            else:
                try:
                    vertical_epsg_code = crs.sub_crs_list[1].to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, crs_id, epsg_code, vertical_epsg_code
                if vertical_epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                    str_error += ("\nEPSG code is None for vertical CRS in:\n{}".format(wkt))
                    return str_error, crs_id, epsg_code, vertical_epsg_code
            if epsg_code != cd.NO_EPSG_CODE and vertical_epsg_code != cd.NO_EPSG_CODE:
                crs_id = ("{}:{}+{}".format(cd.EPSG_TAG, str(epsg_code), str(vertical_epsg_code)))
        else:
            if crs.is_bound:
                try:
                    epsg_code = crs.source_crs.to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, crs_id, epsg_code, vertical_epsg_code
                if epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                    str_error += ("\nEPSG code is None for CRS in:\n{}".format(wkt))
                    return str_error, crs_id, epsg_code, vertical_epsg_code
            else:
                try:
                    epsg_code = crs.to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, crs_id, epsg_code, vertical_epsg_code
                if epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_compound_epgs_codes_from_wkt.__name__
                    str_error += ("\nEPSG code is None for CRS in:\n{}".format(wkt))
                    return str_error, crs_id, epsg_code, vertical_epsg_code
            if epsg_code != cd.NO_EPSG_CODE:
                crs_id = ("{}:{}".format(cd.EPSG_TAG, str(epsg_code)))
        return str_error, crs_id, epsg_code, vertical_epsg_code

    def get_crs_geo2d_ids(self):
        return self.data["CRSs_geo2d_ids"]

    def get_crs_ecef_ids_for_crs_geo2d_id(self,
                                          crs_geo2d_id):
        datum_name = None
        if crs_geo2d_id in self.data["datum_by_crs_id"]:
            datum_name = self.data["datum_by_crs_id"][crs_geo2d_id]
            if datum_name in self.data["CRSs_ecef_ids_by_datum"]:
                return self.data["CRSs_ecef_ids_by_datum"][datum_name]
        base_crs_id = None
        if crs_geo2d_id in self.data["base_crs_id_by_crs_id"]:
            base_crs_id = self.data["base_crs_id_by_crs_id"][crs_geo2d_id]
            if base_crs_id in self.data["CRSs_ecef_ids_by_base_crs_id"]:
                return self.data["CRSs_ecef_ids_by_base_crs_id"][base_crs_id]
        # return self.data["CRSs_ecef_ids"]
        return None

    def get_crs_epsg_codes_from_id(self, crs_id):
        str_error = ''
        epsg_code = cd.NO_EPSG_CODE
        vertical_epsg_code = cd.NO_EPSG_CODE
        if not isinstance(crs_id, str):
            str_error = CRSsTools.__name__ + "." + self.get_crs_epsg_codes_from_id.__name__
            str_error += ("\nArgument must be a string and is: {}".format(str(type(crs_id))))
            return str_error, epsg_code, vertical_epsg_code
        str_aux_error, crs = self.get_crs_from_id(crs_id)
        if str_error:
            str_error = CRSsTools.__name__ + "." + self.get_crs_epsg_codes_from_id.__name__
            str_error += ("\nMaking CRS from id:\n{}\nError:\n{}".format(crs_id, str_aux_error))
            return str_error, epsg_code, vertical_epsg_code
        if crs.is_compound:
            if crs.sub_crs_list[0].is_bound:
                try:
                    epsg_code = crs.sub_crs_list[0].source_crs.to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, epsg_code, vertical_epsg_code
                if epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_crs_epsg_codes_from_id.__name__
                    str_error += ("\nEPSG code is None for horizontal CRS in:\n{}".format(crs_id))
                    return str_error, epsg_code, vertical_epsg_code
            else:
                try:
                    epsg_code = crs.sub_crs_list[0].to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, epsg_code, vertical_epsg_code
                if epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_crs_epsg_codes_from_id.__name__
                    str_error += ("\nEPSG code is None for horizontal CRS in:\n{}".format(crs_id))
                    return str_error, epsg_code, vertical_epsg_code
            if crs.sub_crs_list[1].is_bound:
                try:
                    vertical_epsg_code = crs.sub_crs_list[1].source_crs.to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, epsg_code, vertical_epsg_code
                if vertical_epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_crs_epsg_codes_from_id.__name__
                    str_error += ("\nEPSG code is None for vertical CRS in:\n{}".format(crs_id))
                    return str_error, epsg_code, vertical_epsg_code
            else:
                try:
                    vertical_epsg_code = crs.sub_crs_list[1].to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, epsg_code, vertical_epsg_code
                if vertical_epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_crs_epsg_codes_from_id.__name__
                    str_error += ("\nEPSG code is None for vertical CRS in:\n{}".format(crs_id))
                    return str_error, epsg_code, vertical_epsg_code
            if epsg_code != cd.NO_EPSG_CODE and vertical_epsg_code != cd.NO_EPSG_CODE:
                crs_id = ("{}:{}+{}".format(cd.EPSG_TAG, str(epsg_code), str(vertical_epsg_code)))
        else:
            if crs.is_bound:
                try:
                    epsg_code = crs.source_crs.to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, epsg_code, vertical_epsg_code
                if epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_crs_epsg_codes_from_id.__name__
                    str_error += ("\nEPSG code is None for CRS in:\n{}".format(crs_id))
                    return str_error, epsg_code, vertical_epsg_code
            else:
                try:
                    epsg_code = crs.to_epsg()
                except CRSError as e:
                    str_error = str(e)
                    return str_error, epsg_code, vertical_epsg_code
                if epsg_code is None:
                    str_error = CRSsTools.__name__ + "." + self.get_crs_epsg_codes_from_id.__name__
                    str_error += ("\nEPSG code is None for CRS in:\n{}".format(crs_id))
                    return str_error, epsg_code, vertical_epsg_code
            if epsg_code != cd.NO_EPSG_CODE:
                crs_id = ("{}:{}".format(cd.EPSG_TAG, str(epsg_code)))
        return str_error, epsg_code, vertical_epsg_code

    def get_crs_geo3d_ids_for_crs_geo2d_id(self,
                                           crs_geo2d_id):
        datum_name = None
        if crs_geo2d_id in self.data["datum_by_crs_id"]:
            datum_name = self.data["datum_by_crs_id"][crs_geo2d_id]
            if datum_name in self.data["CRSs_geo3d_ids_by_datum"]:
                return self.data["CRSs_geo3d_ids_by_datum"][datum_name]
        base_crs_id = None
        if crs_geo2d_id in self.data["base_crs_id_by_crs_id"]:
            base_crs_id = self.data["base_crs_id_by_crs_id"][crs_geo2d_id]
            if base_crs_id in self.data["CRSs_geo3d_ids_by_base_crs_id"]:
                return self.data["CRSs_geo3d_ids_by_base_crs_id"][base_crs_id]
        # return self.data["CRSs_geo3d_ids"]
        return None

    def get_crs_geo3d_ids(self):
        return self.data["CRSs_geo3d_ids"]

    def get_crs_projected_ids(self):
        return self.data["CRSs_projected_ids"]

    def get_crs_info_as_text(self, crs_id):
        str_error = ""
        crs_info_as_text = None
        if not crs_id in self.data['CRS_info_by_id']:
            str_error = CRSsTools.__name__ + "." + self.get_ellipsoid.__name__
            str_error += ("\nCRS: {} not found".format(crs_id))
            return str_error, crs_info_as_text
        crs_info = self.data['CRS_info_by_id'][crs_id]
        crs_info_keys = crs_info.keys()
        crs_info_as_text = ''
        for key in crs_info_keys:
            crs_info_as_text = crs_info_as_text + '- ' + key + ': '
            value = crs_info[key]
            if isinstance(value, dict):
                str_value = ''
                for key_in_value in value:
                    str_value += '\n  - '
                    str_value += key_in_value
                    str_value += ': '
                    str_value += value[key_in_value]
            else:
                str_value = value
            crs_info_as_text += str_value
            crs_info_as_text += '\n'
        return str_error, crs_info_as_text

    def get_crs_projected_ids_for_crs_geo2d_id(self,
                                               crs_geo2d_id):
        datum_name = None
        if crs_geo2d_id in self.data["datum_by_crs_id"]:
            datum_name = self.data["datum_by_crs_id"][crs_geo2d_id]
            if datum_name in self.data["CRSs_projected_ids_by_datum"]:
                return self.data["CRSs_projected_ids_by_datum"][datum_name]
        base_crs_id = None
        if crs_geo2d_id in self.data["base_crs_id_by_crs_id"]:
            base_crs_id = self.data["base_crs_id_by_crs_id"][crs_geo2d_id]
            if base_crs_id in self.data["CRSs_projected_ids_by_base_crs_id"]:
                return self.data["CRSs_projected_ids_by_base_crs_id"][base_crs_id]
        # return self.data["CRSs_projected_ids"]
        return None

    def get_crs_summary(self, crs_id):
        str_error = ""
        crs_summary = None
        if not crs_id in self.data['CRS_info_by_id']:
            str_error = CRSsTools.__name__ + "." + self.get_ellipsoid.__name__
            str_error += ("\nCRS: {} not found".format(crs_id))
            return str_error, crs_summary
        crs_summary = crs_id + ', ' + self.data['CRS_info_by_id'][crs_id]['name']
        return str_error, crs_summary

    def get_crs_vertical_ids(self):
        return self.data["CRSs_vertical_ids"]

    def get_crs_vertical_ids_for_crs_geo2d_id(self,
                                              crs_geo2d_id):
        # datum_name = None
        # if crs_geo2d_id in self.data["datum_by_crs_id"]:
        #     datum_name = self.data["datum_by_crs_id"][crs_geo2d_id]
        #     if datum_name in self.data["CRSs_projected_ids_by_datum"]:
        #         return self.data["CRSs_projected_ids_by_datum"][datum_name]
        base_crs_id = None
        if crs_geo2d_id in self.data["base_crs_id_by_crs_id"]:
            base_crs_id = self.data["base_crs_id_by_crs_id"][crs_geo2d_id]
            if base_crs_id in self.data["CRSs_vertical_ids_by_base_crs_id"]:
                return self.data["CRSs_vertical_ids_by_base_crs_id"][base_crs_id]
        # return self.data["CRSs_vertical_ids"]
        return None

    def get_ellipsoid(self, crs_id):
        str_error = ""
        ellipsoid = None
        str_aux_error, is_geographic = self.is_geographic(crs_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_ellipsoid.__name__
            str_error += ("\nGetting CRS: {} is geographic, error:\n{}".format(crs_id, str_aux_error))
            return str_error, ellipsoid
        crs = self.CRSs[crs_id]
        if not is_geographic:
            if not crs.geodetic_crs:
                str_error = CRSsTools.__name__ + "." + self.get_ellipsoid.__name__
                str_error += ("\nCRS: {} must be geographic,".format(crs_id))
                return str_error, ellipsoid
        if is_geographic:
            ellipsoid = crs.get_geod()
        else:
            ellipsoid = crs.geodetic_crs.get_geod()
        return str_error, ellipsoid

    def get_jacobian(self,
                     crs_source_id,
                     crs_target_id,
                     source_point,
                     target_point,
                     crs_source_compound_id = None):
        str_error = ""
        jacobian_matrix = None
        if crs_source_id == crs_target_id:
            return str_error, jacobian_matrix
        if not isinstance(source_point, list):
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += f"\nSource point must be a list"
            return str_error, jacobian_matrix
        source_dimension = len(source_point)
        if not isinstance(target_point, list):
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += f"\nTarget point must be a list"
            return str_error, jacobian_matrix
        target_dimension = len(target_point)
        str_aux_error, crs_source_is_geographic = self.is_geographic(crs_source_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += ('\nGetting CRS: {} is geographic, error:\n{}'.format(crs_source_id, str_aux_error))
            return str_error, jacobian_matrix
        str_aux_error, crs_source_is_projected = self.is_projected(crs_source_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += ('\nGetting CRS: {} is projected, error:\n{}'.format(crs_source_id, str_aux_error))
            return str_error, jacobian_matrix
        str_aux_error, crs_source_is_geocentric = self.is_geocentric(crs_source_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += ('\nGetting CRS: {} is geocentric, error:\n{}'.format(crs_source_id, str_aux_error))
            return str_error, jacobian_matrix
        str_aux_error, crs_source_is_only_vertical = self.is_only_vertical(crs_source_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += ('\nGetting CRS: {} is vertical, error:\n{}'.format(crs_source_id, str_aux_error))
            return str_error, jacobian_matrix
        str_aux_error, crs_target_is_geographic = self.is_geographic(crs_target_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += ('\nGetting CRS: {} is geographic, error:\n{}'.format(crs_target_id, str_aux_error))
            return str_error, jacobian_matrix
        str_aux_error, crs_target_is_projected = self.is_projected(crs_target_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += ('\nGetting CRS: {} is projected, error:\n{}'.format(crs_target_id, str_aux_error))
            return str_error, jacobian_matrix
        str_aux_error, crs_target_is_geocentric = self.is_geocentric(crs_target_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += ('\nGetting CRS: {} is geocentric, error:\n{}'.format(crs_target_id, str_aux_error))
            return str_error, jacobian_matrix
        str_aux_error, crs_target_is_only_vertical = self.is_only_vertical(crs_target_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
            str_error += ('\nGetting CRS: {} is vertical, error:\n{}'.format(crs_target_id, str_aux_error))
            return str_error, jacobian_matrix
        jacobian_matrix = np.zeros((target_dimension, source_dimension))
        increment_lineal_2d_3d = cd.CRS_DIFFERENTIAL_2D_3D_LINEAL_INCREMENT
        increment_lineal_H = cd.CRS_DIFFERENTIAL_H_INCREMENT
        increment_deg = increment_lineal_2d_3d / cd.CRS_CONSTANT_JACOBI_SPHERE_RADIUS * 180. / np.pi
        # increment_rad = increment_lineal_2d_3d / cd.CRS_CONSTANT_JACOBI_SPHERE_RADIUS
        for pos_source_coordinate in range(source_dimension):
            inc_point = [source_point.copy()]
            increment_is_deg = False
            if crs_source_is_geographic or crs_source_is_only_vertical:
                if pos_source_coordinate < 2:
                    increment = increment_deg
                    increment_is_deg = True
                else:
                    increment = increment_lineal_H
            elif crs_source_is_geocentric:
                increment = increment_lineal_2d_3d
            else: # projected
                increment = increment_lineal_2d_3d
                if pos_source_coordinate == 2:
                    increment = increment_lineal_H
            inc_point[0][pos_source_coordinate] = inc_point[0][pos_source_coordinate] + increment
            str_aux_error = ''
            if not crs_source_is_only_vertical:
                str_aux_error = self.operation(crs_source_id, crs_target_id, inc_point)
            elif crs_source_compound_id is not None:
                str_aux_error = self.operation(crs_source_compound_id, crs_target_id, inc_point)
            if str_aux_error:
                str_error = CRSsTools.__name__ + "." + self.get_jacobian.__name__
                str_error += ('\nIn operation from CRS: {} to CRS: {}, error:\n{}'.
                              format(crs_source_id, crs_target_id, str_aux_error))
                return str_error, jacobian_matrix
            inc_point = inc_point[0]
            for pos_target_coordinate in range(target_dimension):
                coordinate_increment = inc_point[pos_target_coordinate] - target_point[pos_target_coordinate]
                partial = coordinate_increment / increment
                # if (crs_target_is_geographic or crs_target_is_only_vertical) and pos_target_coordinate < 2:
                #     if not increment_is_deg:
                #         increment_derivate = increment / cd.CRS_CONSTANT_JACOBI_SPHERE_RADIUS * 180. / np.pi
                #     else:
                #         increment_derivate = increment
                # else:
                #     if not increment_is_deg:
                #         increment_derivate = increment
                #     else:
                #         increment_derivate = increment * np.pi / 180. * cd.CRS_CONSTANT_JACOBI_SPHERE_RADIUS
                #         # if pos_target_coordinate < 2:
                #         #     increment_derivate = increment_lineal_2d_3d
                #         # else:
                #         #     increment_derivate = increment_lineal_H
                # partial = coordinate_increment / increment_derivate
                jacobian_matrix[pos_target_coordinate][pos_source_coordinate] = partial
        return str_error, jacobian_matrix

    def get_point_ellipsoid_euler_radius(self, crs_id, fc, sc, azimuth):
        str_error = ''
        azimuth_rad = azimuth * math.pi / 180.
        radius = None
        str_error, ellipsoid = self.get_ellipsoid(crs_id)
        if str_error:
            return str_error, radius
        a = ellipsoid.a
        b = ellipsoid.b
        e2 = ellipsoid.es
        e12 = (a ** 2 - b ** 2.) / (a ** 2)
        e22 = (a ** 2 - b ** 2.) / (b ** 2)
        crs_geo2d_id = self.get_crs_geo2d_for_crs(crs_id)
        if crs_geo2d_id is None:
            str_error = ('Not found Geodetic 2D CRS for crs: {}'.format(crs_id))
            return str_error, radius
        latitude = sc
        if crs_id != crs_geo2d_id:
            target_coordinates = [[fc, sc, 0.]]
            str_error = self.operation(crs_id, crs_geo2d_id, target_coordinates)
            if str_error:
                return str_error, radius
            latitude = target_coordinates[0][1]
        latitude_rad = latitude * math.pi / 180.
        s_latitude = math.sin(latitude_rad)
        rho = a * (1. - e2) / ((1. - e2 * s_latitude ** 2.) ** (3. / 2.))
        nu= a / ((1. - e2 * s_latitude ** 2.) ** (1. / 2.))
        s_azimuth = math.sin(azimuth_rad)
        c_azimuth = math.cos(azimuth_rad)
        radius = rho * nu /(rho * s_azimuth ** 2. + nu * c_azimuth ** 2.)
        return str_error, radius

    def get_point_ellipsoid_gaussian_radius(self, crs_id, fc, sc):
        str_error = ''
        radius = None
        str_error, parallel_radius = self.get_point_ellipsoid_parallel_radius(crs_id, fc, sc)
        if str_error:
            return str_error, radius
        str_error, meridian_radius = self.get_point_ellipsoid_meridian_radius(crs_id, fc, sc)
        if str_error:
            return str_error, radius
        radius = math.sqrt(parallel_radius * meridian_radius)
        return str_error, radius

    def get_point_ellipsoid_meridian_radius(self, crs_id, fc, sc):
        str_error = ''
        radius = None
        str_error, ellipsoid = self.get_ellipsoid(crs_id)
        if str_error:
            return str_error, radius
        a = ellipsoid.a
        b = ellipsoid.b
        e2 = ellipsoid.es
        e12 = (a ** 2 - b ** 2.) / (a ** 2)
        e22 = (a ** 2 - b ** 2.) / (b ** 2)
        crs_geo2d_id = self.get_crs_geo2d_for_crs(crs_id)
        if crs_geo2d_id is None:
            str_error = ('Not found Geodetic 2D CRS for crs: {}'.format(crs_id))
            return str_error, radius
        latitude = sc
        if crs_id != crs_geo2d_id:
            target_coordinates = [[fc, sc, 0.]]
            str_error = self.operation(crs_id, crs_geo2d_id, target_coordinates)
            if str_error:
                return str_error, radius
            latitude = target_coordinates[0][1]
        latitude_rad = latitude * math.pi / 180.
        s_latitude = math.sin(latitude_rad)
        rho = a * (1. - e2) / ((1. - e2 * s_latitude ** 2.) ** (3. / 2.))
        radius = rho
        return str_error, radius

    def get_point_ellipsoid_parallel_radius(self, crs_id, fc, sc):
        str_error = ''
        radius = None
        str_error, ellipsoid = self.get_ellipsoid(crs_id)
        if str_error:
            return str_error, radius
        a = ellipsoid.a
        b = ellipsoid.b
        e2 = ellipsoid.es
        e12 = (a ** 2 - b ** 2.) / (a ** 2)
        e22 = (a ** 2 - b ** 2.) / (b ** 2)
        crs_geo2d_id = self.get_crs_geo2d_for_crs(crs_id)
        if crs_geo2d_id is None:
            str_error = ('Not found Geodetic 2D CRS for crs: {}'.format(crs_id))
            return str_error, radius
        latitude = sc
        if crs_id != crs_geo2d_id:
            target_coordinates = [[fc, sc, 0.]]
            str_error = self.operation(crs_id, crs_geo2d_id, target_coordinates)
            if str_error:
                return str_error, radius
            latitude = target_coordinates[0][1]
        latitude_rad = latitude * math.pi / 180.
        s_latitude = math.sin(latitude_rad)
        c_latitude = math.cos(latitude_rad)
        nu = a / ((1. - e2 * s_latitude ** 2.) ** (1. / 2.))
        radius = nu * c_latitude
        return str_error, radius

    def initialize(self):
        self.json_data_file_path = None
        self.CRSs = {}
        self.CRSOperations = {}
        self.CRS_geo3d_id_by_enu_id = {}
        self.CRSOperation_by_enu_id = {}
        self.data = {}
        self.exists_crss_info = False
        # self.CRSs_compound_ids = []
        self.data["CRSs_ecef_ids"] = []
        self.data["CRSs_geo2d_ids"] = []
        self.data["CRSs_geo3d_ids"] = []
        self.data["CRSs_projected_ids"] = []
        self.data["CRSs_vertical_ids"] = []
        self.data["CRSs_compound_ids"] = []
        self.data["datum_by_crs_id"] = {}
        self.data["CRSs_geo2d_ids_by_datum"] = {}
        self.data["CRSs_geo3d_ids_by_datum"] = {}
        self.data["CRSs_ecef_ids_by_datum"] = {}
        self.data["CRSs_projected_ids_by_datum"] = {}
        self.data["base_crs_id_by_crs_id"] = {}
        self.data["CRSs_geo2d_ids_by_base_crs_id"] = {}
        self.data["CRSs_geo3d_ids_by_base_crs_id"] = {}
        self.data["CRSs_ecef_ids_by_base_crs_id"] = {}
        self.data["CRSs_projected_ids_by_base_crs_id"] = {}
        self.data["CRSs_vertical_ids_by_base_crs_id"] = {}
        self.data['CRS_info_by_id'] = {}
        data_file_name = cd.JSON_DATA_FILE_BASE_NAME + cd.JSON_DATA_FILE_BASE_NAME_PROJ_VERSION_TAG
        data_file_name += self.proj_version
        data_file_name += cd.JSON_DATA_FILE_BASE_NAME_EPSG_DATABASE_VERSION_TAG
        data_file_name += self.epsg_version
        data_file_name += ".json"
        self.json_data_file_path = os.path.join(os.path.dirname(__file__), data_file_name)
        self.json_data_file_path = os.path.normcase(self.json_data_file_path)
        if os.path.exists(self.json_data_file_path):
            with open(self.json_data_file_path, 'r') as data_file:
                self.data = json.load(data_file)
            data_is_valid = True
            if (not "CRSs_geo2d_ids_by_datum" in self.data
                    or not "CRSs_geo3d_ids_by_datum" in self.data
                    or not "CRSs_ecef_ids_by_datum" in self.data
                    or not "CRSs_projected_ids_by_datum" in self.data
                    or not "CRSs_geo2d_ids_by_base_crs_id" in self.data
                    or not "CRSs_geo3d_ids_by_base_crs_id" in self.data
                    or not "CRSs_ecef_ids_by_base_crs_id" in self.data
                    or not "CRSs_projected_ids_by_base_crs_id" in self.data
                    or not "CRSs_vertical_ids_by_base_crs_id" in self.data):
                data_is_valid = False
            if data_is_valid:
                return
        # Geo2D
        crs_info_list = database.query_crs_info(auth_name = 'EPSG',
                                                pj_types = "GEOGRAPHIC_2D_CRS")
        crs_list = []
        for info in crs_info_list:
            crs_id = "EPSG:" + info[1]
            crsInfo = {}
            crsInfo["auth_name"] = info.auth_name
            crsInfo["name"] = info.name
            crsInfo["code"] = info.code
            crsInfo["type"] = info.type.name
            crsInfo["deprecated"] = "False"
            if info.deprecated:
                crsInfo["deprecated"] = "True"
            crsInfo["area_of_use"] = {}
            crsInfo["area_of_use"]["name"] = info.area_of_use.name
            crsInfo["area_of_use"]["north"] = str(info.area_of_use.north)
            crsInfo["area_of_use"]["south"] = str(info.area_of_use.south)
            crsInfo["area_of_use"]["west"] = str(info.area_of_use.west)
            crsInfo["area_of_use"]["east"] = str(info.area_of_use.east)
            self.data['CRS_info_by_id'][crs_id] = crsInfo
            crs = CRS(crs_id)
            base_crs = crs.geodetic_crs
            if base_crs:
                base_crs_epsg = base_crs.to_authority('EPSG')
                if base_crs_epsg:
                    base_crs_id = "EPSG:" + base_crs_epsg[1]
                    self.data["base_crs_id_by_crs_id"][crs_id] = base_crs_id
                    if not base_crs_id in self.data["CRSs_geo2d_ids_by_base_crs_id"]:
                        self.data["CRSs_geo2d_ids_by_base_crs_id"][base_crs_id] = []
                    if not crs_id in self.data["CRSs_geo2d_ids_by_base_crs_id"][base_crs_id]:
                        self.data["CRSs_geo2d_ids_by_base_crs_id"][base_crs_id].append(crs_id)
            datum = crs.datum
            if datum:
                datum_name = datum.name
                if datum_name:
                    self.data["datum_by_crs_id"][crs_id] = datum_name
                    if not datum_name in self.data["CRSs_geo2d_ids_by_datum"]:
                        self.data["CRSs_geo2d_ids_by_datum"][datum_name] = []
                    if not crs_id in self.data["CRSs_geo2d_ids_by_datum"][datum_name]:
                        self.data["CRSs_geo2d_ids_by_datum"][datum_name].append(crs_id)
            crs_list.append(crs_id)
        # crs_list = ["EPSG:" + info[1] for info in crs_info_list]
        self.data["CRSs_geo2d_ids"] = sorted(crs_list)

        # # Geo3D
        crs_info_list = database.query_crs_info(auth_name = 'EPSG',
                                                pj_types = "GEOGRAPHIC_3D_CRS")
        crs_list = []
        for info in crs_info_list:
            crs_id = "EPSG:" + info[1]
            crsInfo = {}
            crsInfo["auth_name"] = info.auth_name
            crsInfo["name"] = info.name
            crsInfo["code"] = info.code
            crsInfo["type"] = info.type.name
            crsInfo["deprecated"] = "False"
            if info.deprecated:
                crsInfo["deprecated"] = "True"
            crsInfo["area_of_use"] = {}
            crsInfo["area_of_use"]["name"] = info.area_of_use.name
            crsInfo["area_of_use"]["north"] = str(info.area_of_use.north)
            crsInfo["area_of_use"]["south"] = str(info.area_of_use.south)
            crsInfo["area_of_use"]["west"] = str(info.area_of_use.west)
            crsInfo["area_of_use"]["east"] = str(info.area_of_use.east)
            self.data['CRS_info_by_id'][crs_id] = crsInfo
            crs = CRS(crs_id)
            base_crs = crs.geodetic_crs
            if base_crs:
                base_crs_epsg = base_crs.to_authority('EPSG')
                if base_crs_epsg:
                    base_crs_id = "EPSG:" + base_crs_epsg[1]
                    self.data["base_crs_id_by_crs_id"][crs_id] = base_crs_id
                    if not base_crs_id in self.data["CRSs_geo3d_ids_by_base_crs_id"]:
                        self.data["CRSs_geo3d_ids_by_base_crs_id"][base_crs_id] = []
                    if not crs_id in self.data["CRSs_geo3d_ids_by_base_crs_id"][base_crs_id]:
                        self.data["CRSs_geo3d_ids_by_base_crs_id"][base_crs_id].append(crs_id)
            datum = crs.datum
            if datum:
                datum_name = datum.name
                if datum_name:
                    self.data["datum_by_crs_id"][crs_id] = datum_name
                    if not datum_name in self.data["CRSs_geo3d_ids_by_datum"]:
                        self.data["CRSs_geo3d_ids_by_datum"][datum_name] = []
                    if not crs_id in self.data["CRSs_geo3d_ids_by_datum"][datum_name]:
                        self.data["CRSs_geo3d_ids_by_datum"][datum_name].append(crs_id)
            crs_list.append(crs_id)
        # crs_list = ["EPSG:" + info[1] for info in crs_info_list]
        self.data["CRSs_geo3d_ids"] = sorted(crs_list)

        # ECEF
        crs_info_list = database.query_crs_info(auth_name = 'EPSG',
                                                pj_types = "GEOCENTRIC_CRS")
        crs_list = []
        for info in crs_info_list:
            crs_id = "EPSG:" + info[1]
            crsInfo = {}
            crsInfo["auth_name"] = info.auth_name
            crsInfo["name"] = info.name
            crsInfo["code"] = info.code
            crsInfo["type"] = info.type.name
            crsInfo["deprecated"] = "False"
            if info.deprecated:
                crsInfo["deprecated"] = "True"
            crsInfo["area_of_use"] = {}
            crsInfo["area_of_use"]["name"] = info.area_of_use.name
            crsInfo["area_of_use"]["north"] = str(info.area_of_use.north)
            crsInfo["area_of_use"]["south"] = str(info.area_of_use.south)
            crsInfo["area_of_use"]["west"] = str(info.area_of_use.west)
            crsInfo["area_of_use"]["east"] = str(info.area_of_use.east)
            self.data['CRS_info_by_id'][crs_id] = crsInfo
            crs = CRS(crs_id)
            base_crs = crs.geodetic_crs
            if base_crs:
                base_crs_epsg = base_crs.to_authority('EPSG')
                if base_crs_epsg:
                    base_crs_id = "EPSG:" + base_crs_epsg[1]
                    self.data["base_crs_id_by_crs_id"][crs_id] = base_crs_id
                    if not base_crs_id in self.data["CRSs_ecef_ids_by_base_crs_id"]:
                        self.data["CRSs_ecef_ids_by_base_crs_id"][base_crs_id] = []
                    if not crs_id in self.data["CRSs_ecef_ids_by_base_crs_id"][base_crs_id]:
                        self.data["CRSs_ecef_ids_by_base_crs_id"][base_crs_id].append(crs_id)
            datum = crs.datum
            if datum:
                datum_name = datum.name
                if datum_name:
                    self.data["datum_by_crs_id"][crs_id] = datum_name
                    if not datum_name in self.data["CRSs_ecef_ids_by_datum"]:
                        self.data["CRSs_ecef_ids_by_datum"][datum_name] = []
                    if not crs_id in self.data["CRSs_ecef_ids_by_datum"][datum_name]:
                        self.data["CRSs_ecef_ids_by_datum"][datum_name].append(crs_id)
            crs_list.append(crs_id)
        # crs_list = ["EPSG:" + info[1] for info in crs_info_list]
        self.data["CRSs_ecef_ids"] = sorted(crs_list)

        # Projected
        crs_info_list = database.query_crs_info(auth_name = 'EPSG',
                                                pj_types = "PROJECTED_CRS")
        crs_list = []
        for info in crs_info_list:
            crs_id = "EPSG:" + info[1]
            crsInfo = {}
            crsInfo["auth_name"] = info.auth_name
            crsInfo["name"] = info.name
            crsInfo["code"] = info.code
            crsInfo["type"] = info.type.name
            crsInfo["deprecated"] = "False"
            if info.deprecated:
                crsInfo["deprecated"] = "True"
            crsInfo["area_of_use"] = {}
            crsInfo["area_of_use"]["name"] = info.area_of_use.name
            crsInfo["area_of_use"]["north"] = str(info.area_of_use.north)
            crsInfo["area_of_use"]["south"] = str(info.area_of_use.south)
            crsInfo["area_of_use"]["west"] = str(info.area_of_use.west)
            crsInfo["area_of_use"]["east"] = str(info.area_of_use.east)
            self.data['CRS_info_by_id'][crs_id] = crsInfo
            crs = CRS(crs_id)
            base_crs = crs.geodetic_crs
            if base_crs:
                base_crs_epsg = base_crs.to_authority('EPSG')
                if base_crs_epsg:
                    base_crs_id = "EPSG:" + base_crs_epsg[1]
                    self.data["base_crs_id_by_crs_id"][crs_id] = base_crs_id
                    if not base_crs_id in self.data["CRSs_projected_ids_by_base_crs_id"]:
                        self.data["CRSs_projected_ids_by_base_crs_id"][base_crs_id] = []
                    if not crs_id in self.data["CRSs_projected_ids_by_base_crs_id"][base_crs_id]:
                        self.data["CRSs_projected_ids_by_base_crs_id"][base_crs_id].append(crs_id)
            datum = crs.datum
            if datum:
                datum_name = datum.name
                if datum_name:
                    self.data["datum_by_crs_id"][crs_id] = datum_name
                    if not datum_name in self.data["CRSs_projected_ids_by_datum"]:
                        self.data["CRSs_projected_ids_by_datum"][datum_name] = []
                    if not crs_id in self.data["CRSs_projected_ids_by_datum"][datum_name]:
                        self.data["CRSs_projected_ids_by_datum"][datum_name].append(crs_id)
            crs_list.append(crs_id)
        # crs_list = ["EPSG:" + info[1] for info in crs_info_list]
        self.data["CRSs_projected_ids"] = sorted(crs_list)

        # Vertical
        crs_vertical_auth_names = ['EPSG', cd.EPSG_DB_LVCRS_TAG] #no problem is not exists local
        crs_list = []
        for auth_name in crs_vertical_auth_names:
            crs_info_list = database.query_crs_info(auth_name,
                                                    pj_types = "VERTICAL_CRS")
            for info in crs_info_list:
                crs_id = auth_name + ":" + info[1]
                crsInfo = {}
                crsInfo["auth_name"] = info.auth_name
                crsInfo["name"] = info.name
                crsInfo["code"] = info.code
                crsInfo["type"] = info.type.name
                crsInfo["deprecated"] = "False"
                if info.deprecated:
                    crsInfo["deprecated"] = "True"
                crsInfo["area_of_use"] = {}
                crsInfo["area_of_use"]["name"] = info.area_of_use.name
                crsInfo["area_of_use"]["north"] = str(info.area_of_use.north)
                crsInfo["area_of_use"]["south"] = str(info.area_of_use.south)
                crsInfo["area_of_use"]["west"] = str(info.area_of_use.west)
                crsInfo["area_of_use"]["east"] = str(info.area_of_use.east)
                self.data['CRS_info_by_id'][crs_id] = crsInfo
                # crs = CRS(crs_id)
                crs_list.append(crs_id)
        # crs_list = ["EPSG:" + info[1] for info in crs_info_list]
        self.data["CRSs_vertical_ids"] = sorted(crs_list)

        # Vertical from Compound
        # crs_info_list = database.query_crs_info(auth_name='EPSG',
        #                                         pj_types="VERTICAL_CRS")
        crs_info_list = database.query_crs_info(auth_name = 'EPSG',
                                                pj_types = "COMPOUND_CRS")
        crs_list = []
        for info in crs_info_list:
            crs_id = "EPSG:" + info[1]
            crsInfo = {}
            crsInfo["auth_name"] = info.auth_name
            crsInfo["name"] = info.name
            crsInfo["code"] = info.code
            crsInfo["type"] = info.type.name
            crsInfo["deprecated"] = "False"
            if info.deprecated:
                crsInfo["deprecated"] = "True"
            crsInfo["area_of_use"] = {}
            crsInfo["area_of_use"]["name"] = info.area_of_use.name
            crsInfo["area_of_use"]["north"] = str(info.area_of_use.north)
            crsInfo["area_of_use"]["south"] = str(info.area_of_use.south)
            crsInfo["area_of_use"]["west"] = str(info.area_of_use.west)
            crsInfo["area_of_use"]["east"] = str(info.area_of_use.east)
            self.data['CRS_info_by_id'][crs_id] = crsInfo
            crs = CRS(crs_id)
            crs_list.append(crs_id)
            crss_list = crs.sub_crs_list
            crs_2d_id = None
            crs_v_id = None
            if crss_list:
                if len(crss_list) > 0:
                    crs_2d = crss_list[0]
                    crs_2d_epsg_code = crs_2d.to_epsg()
                    if crs_2d_epsg_code:
                        crs_2d_id = "EPSG:" + str(crs_2d_epsg_code)
                if len(crss_list) > 1:
                    crs_v = crss_list[1]
                    crs_v_epsg_code = crs_v.to_epsg()
                    if crs_v_epsg_code:
                        crs_v_id = "EPSG:" + str(crs_v_epsg_code)
            if not crs_2d_id or not crs_v_id:
                continue
            if crs_2d_id in self.data["base_crs_id_by_crs_id"]:
                base_crs_id = self.data["base_crs_id_by_crs_id"][crs_2d_id]
                self.data["base_crs_id_by_crs_id"][crs_v_id] = base_crs_id
                if not base_crs_id in self.data["CRSs_vertical_ids_by_base_crs_id"]:
                    self.data["CRSs_vertical_ids_by_base_crs_id"][base_crs_id] = []
                if not crs_v_id in self.data["CRSs_vertical_ids_by_base_crs_id"][base_crs_id]:
                    self.data["CRSs_vertical_ids_by_base_crs_id"][base_crs_id].append(crs_v_id)
        self.data["CRSs_compound_ids"] = sorted(crs_list)

        # sort list in containers
        for datum_id in self.data["CRSs_geo2d_ids_by_datum"]:
            values = self.data["CRSs_geo2d_ids_by_datum"][datum_id]
            self.data["CRSs_geo2d_ids_by_datum"][datum_id] = sorted(values)
        for datum_id in self.data["CRSs_geo3d_ids_by_datum"]:
            values = self.data["CRSs_geo3d_ids_by_datum"][datum_id]
            self.data["CRSs_geo3d_ids_by_datum"][datum_id] = sorted(values)
        for datum_id in self.data["CRSs_ecef_ids_by_datum"]:
            values = self.data["CRSs_ecef_ids_by_datum"][datum_id]
            self.data["CRSs_ecef_ids_by_datum"][datum_id] = sorted(values)
        for datum_id in self.data["CRSs_projected_ids_by_datum"]:
            values = self.data["CRSs_projected_ids_by_datum"][datum_id]
            self.data["CRSs_projected_ids_by_datum"][datum_id] = sorted(values)
        for crs_id in self.data["CRSs_geo2d_ids_by_base_crs_id"]:
            values = self.data["CRSs_geo2d_ids_by_base_crs_id"][crs_id]
            self.data["CRSs_geo2d_ids_by_base_crs_id"][crs_id] = sorted(values)
        for crs_id in self.data["CRSs_geo3d_ids_by_base_crs_id"]:
            values = self.data["CRSs_geo3d_ids_by_base_crs_id"][crs_id]
            self.data["CRSs_geo3d_ids_by_base_crs_id"][crs_id] = sorted(values)
        for crs_id in self.data["CRSs_ecef_ids_by_base_crs_id"]:
            values = self.data["CRSs_ecef_ids_by_base_crs_id"][crs_id]
            self.data["CRSs_ecef_ids_by_base_crs_id"][crs_id] = sorted(values)
        for crs_id in self.data["CRSs_projected_ids_by_base_crs_id"]:
            values = self.data["CRSs_projected_ids_by_base_crs_id"][crs_id]
            self.data["CRSs_projected_ids_by_base_crs_id"][crs_id] = sorted(values)
        for crs_id in self.data["CRSs_vertical_ids_by_base_crs_id"]:
            values = self.data["CRSs_vertical_ids_by_base_crs_id"][crs_id]
            self.data["CRSs_vertical_ids_by_base_crs_id"][crs_id] = sorted(values)

        with open(self.json_data_file_path, 'w') as data_file:
            data_file.write(json.dumps(self.data))

    def is_3d(self,
              crs_id):
        str_error = ""
        is_3d = False
        if crs_id in self.CRS_geo3d_id_by_enu_id:
            return str_error, is_3d
        if crs_id == cd.VERTICAL_ELLIPSOID_TAG:
            return str_error, is_3d
        if not crs_id in self.CRSs:
            try:
                crs_source = CRS(crs_id).to_3d()
            except:
                str_error = CRSsTools.__name__ + "." + self.is_3d.__name__
                str_error += f'\nFor CRS: {crs_id}'
                str_error += f"\nError making CRS"
                return str_error, is_3d
            self.CRSs[crs_id] = crs_source
        if (crs_id in self.data['CRSs_ecef_ids']
                or crs_id in self.data['CRSs_geo3d_ids']
                or crs_id in self.data['CRSs_compound_ids']):
            is_3d = True
        return str_error, is_3d

    def is_compound(self,
                         crs_id):
        str_error = ""
        is_compound = False
        if crs_id in self.CRS_geo3d_id_by_enu_id or cd.ENU_TAG in crs_id:
            return str_error, is_compound
        if crs_id == cd.VERTICAL_ELLIPSOID_TAG:
            return str_error, is_compound
        if not crs_id in self.CRSs:
            try:
                crs_source = CRS(crs_id).to_3d()
            except:
                str_error = CRSsTools.__name__ + "." + self.is_only_vertical.__name__
                str_error += f'\nFor CRS: {crs_id}'
                str_error += f"\nError making CRS"
                return str_error, is_compound
            self.CRSs[crs_id] = crs_source
        is_compound = self.CRSs[crs_id].is_compound
        return str_error, is_compound

    def is_geocentric(self,
                      crs_id):
        str_error = ""
        is_geocentric = False
        if crs_id in self.CRS_geo3d_id_by_enu_id or cd.ENU_TAG in crs_id:
            return str_error, is_geocentric
        if crs_id == cd.VERTICAL_ELLIPSOID_TAG:
            return str_error, is_geocentric
        if not crs_id in self.CRSs:
            try:
                crs_source = CRS(crs_id).to_3d()
            except:
                str_error = CRSsTools.__name__ + "." + self.is_geocentric.__name__
                str_error += f'\nFor CRS: {crs_id}'
                str_error += f"\nError making CRS"
                return str_error, is_geocentric
            self.CRSs[crs_id] = crs_source
        is_geocentric = self.CRSs[crs_id].is_geocentric
        return str_error, is_geocentric

    def is_geographic(self,
                      crs_id):
        str_error = ""
        is_geographic = False
        if crs_id in self.CRS_geo3d_id_by_enu_id or cd.ENU_TAG in crs_id:
            return str_error, is_geographic
        if crs_id == cd.VERTICAL_ELLIPSOID_TAG:
            return str_error, is_geographic
        if not crs_id in self.CRSs:
            try:
                crs_source = CRS(crs_id).to_3d()
            except:
                str_error = CRSsTools.__name__ + "." + self.is_geographic.__name__
                str_error += f'\nFor CRS: {crs_id}'
                str_error += f"\nError making CRS"
                return str_error, is_geographic
            self.CRSs[crs_id] = crs_source
        is_geographic = self.CRSs[crs_id].is_geographic
        return str_error, is_geographic

    def is_point_inside_vertical_crs_geoid(self,
                                           vertical_crs_id,
                                           point_fc, point_sc, point_tc,
                                           point_crs_id):
        str_error = ""
        if vertical_crs_id.casefold() == (cd.VERTICAL_ELLIPSOID_TAG).casefold(): # no sense
            return str_error, True
        is_point_inside_geoid = False
        if not vertical_crs_id in self.geoid_metadata_by_vertical_crs_id:
            str_error = self.set_geoid_metadata(vertical_crs_id)
            if str_error:
                return str_error, is_point_inside_geoid
        geoid_crs_id = self.geoid_metadata_by_vertical_crs_id[vertical_crs_id][cd.GEOID_METADATA_CRS_ID]
        if geoid_crs_id != point_crs_id:
            target_coordinates = [[point_fc, point_sc, point_tc]]
            str_error = self.operation(point_crs_id, geoid_crs_id, target_coordinates)
            if str_error:
                str_error = ("Error in operation from CRS: {} to geoid CRS: {}:\n{}"
                             .format(point_crs_id, geoid_crs_id, str_error))
                return str_error, is_point_inside_geoid
            point_fc = target_coordinates[0][0]
            point_sc = target_coordinates[0][1]
            point_tc = target_coordinates[0][2]
        if (point_fc >= self.geoid_metadata_by_vertical_crs_id[vertical_crs_id][cd.GEOID_METADATA_NW_FC]
                and point_fc <= self.geoid_metadata_by_vertical_crs_id[vertical_crs_id][cd.GEOID_METADATA_NE_FC]
                and point_sc <= self.geoid_metadata_by_vertical_crs_id[vertical_crs_id][cd.GEOID_METADATA_NW_SC]
                and point_sc >= self.geoid_metadata_by_vertical_crs_id[vertical_crs_id][cd.GEOID_METADATA_SE_SC]):
            is_point_inside_geoid = True
        return str_error, is_point_inside_geoid

    def is_projected(self,
                     crs_id):
        str_error = ""
        is_projected = False
        if crs_id in self.CRS_geo3d_id_by_enu_id or cd.ENU_TAG in crs_id:
            return str_error, is_projected
        if crs_id == cd.VERTICAL_ELLIPSOID_TAG:
            return str_error, is_projected
        if not crs_id in self.CRSs:
            try:
                crs_source = CRS(crs_id).to_3d()
            except:
                str_error = CRSsTools.__name__ + "." + self.is_projected.__name__
                str_error += f'\nFor CRS: {crs_id}'
                str_error += f"\nError making CRS"
                return str_error, is_projected
            self.CRSs[crs_id] = crs_source
        is_projected = self.CRSs[crs_id].is_projected
        return str_error, is_projected

    def is_only_vertical(self,
                         crs_id):
        str_error = ""
        is_vertical = False
        if crs_id in self.CRS_geo3d_id_by_enu_id or cd.ENU_TAG in crs_id:
            return str_error, is_vertical
        if crs_id == cd.VERTICAL_ELLIPSOID_TAG:
            return str_error, True
        if not crs_id in self.CRSs:
            try:
                crs_source = CRS(crs_id).to_3d()
            except:
                str_error = CRSsTools.__name__ + "." + self.is_only_vertical.__name__
                str_error += f'\nFor CRS: {crs_id}'
                str_error += f"\nError making CRS"
                return str_error, is_vertical
            self.CRSs[crs_id] = crs_source
        is_vertical = self.CRSs[crs_id].is_vertical
        if self.CRSs[crs_id].is_compound:
            is_vertical = False
        return str_error, is_vertical

    def is_vertical(self,
                    crs_id):
        str_error = ""
        is_vertical = False
        if crs_id in self.CRS_geo3d_id_by_enu_id:
            return str_error, is_vertical
        if crs_id == cd.VERTICAL_ELLIPSOID_TAG:
            return str_error, True
        if not crs_id in self.CRSs:
            try:
                crs_source = CRS(crs_id).to_3d()
            except:
                str_error = CRSsTools.__name__ + "." + self.is_vertical.__name__
                str_error += f'\nFor CRS: {crs_id}'
                str_error += f"\nError making CRS"
                return str_error, is_vertical
            self.CRSs[crs_id] = crs_source
        is_vertical = self.CRSs[crs_id].is_vertical
        return str_error, is_vertical

    def operation(self,
                  crs_source_id,
                  crs_target_id,
                  points):  # {id,[fc,sc,tc]} or [[],]
        str_error = ""
        points_is_list = False
        points_is_dict = False
        points_is_only_one_point = False
        if isinstance(points, dict):
            points_is_dict = True
        elif isinstance(points, list):
            points_is_list = True
            if not isinstance(points[0], list):  # only one point as list of coordinates
                str_error = CRSsTools.__name__ + "." + self.operation.__name__
                str_error += f"\nPoints must be a dictionary or a list of points"
                return str_error
        if not points_is_dict and not points_is_list:
            str_error = CRSsTools.__name__ + "." + self.operation.__name__
            str_error += f"\nPoints must be a list or a dictionary"
            return str_error
        if crs_source_id == crs_target_id:
            return str_error
        str_aux_error, crs_source_is_only_vertical = self.is_only_vertical(crs_source_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.operation.__name__
            str_error += ('\nGetting CRS: {} is vertical, error:\n{}'.format(crs_source_id, str_aux_error))
            return str_error
        str_aux_error, crs_target_is_only_vertical = self.is_only_vertical(crs_target_id)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.operation.__name__
            str_error += ('\nGetting CRS: {} is vertical, error:\n{}'.format(crs_target_id, str_aux_error))
            return str_error
        if crs_source_is_only_vertical and cd.CRS_OPERATION_FROM_OR_TO_VERTICAL_CRS_GETS_LATITUDE_LONGITUDE_AXIS_ORDER:
            if points_is_dict:
                for point_id in points:
                    fc = points[point_id][0]
                    sc = points[point_id][1]
                    tc = points[point_id][2]
                    points[point_id] = [sc, fc, tc]
            elif points_is_list:
                for np in range(len(points)):
                    fc = points[np][0]
                    sc = points[np][1]
                    tc = points[np][2]
                    points[np] = [sc, fc, tc]
        if not cd.ENU_TAG in crs_source_id:
            if not crs_source_id in self.CRSs:
                try:
                    crs_source = CRS(crs_source_id).to_3d()
                except:
                    str_error = CRSsTools.__name__ + "." + self.operation.__name__
                    str_error += f'\nFor CRS: {crs_source_id}'
                    str_error += f"\nError making CRS"
                    return str_error
                self.CRSs[crs_source_id] = crs_source
        if not cd.ENU_TAG in crs_target_id:
            if not crs_target_id in self.CRSs:
                try:
                    crs_target = CRS(crs_target_id).to_3d()
                except:
                    str_error = CRSsTools.__name__ + "." + self.operation.__name__
                    str_error += f'\nFor CRS: {crs_target_id}'
                    str_error += f"\nError making CRS"
                    return str_error
                self.CRSs[crs_target_id] = crs_target
        crs_source_enu_id = None
        if cd.ENU_TAG in crs_source_id:
            crs_source_enu_id = crs_source_id
            if not crs_source_enu_id in self.CRS_geo3d_id_by_enu_id:
                str_values = crs_source_enu_id.split(cd.CRS_STRING_SEPARATOR)
                if len(str_values) != 4:
                    str_error = CRSsTools.__name__ + "." + self.operation.__name__
                    str_error += f'\nFor ENU CRS: {crs_source_enu_id}'
                    str_error += (f"\nThere are no two strings separated"
                                  f" by {cd.CRS_STRING_SEPARATOR} in {crs_source_enu_id}")
                    return str_error
                crs_enu_geographic_base_id = str_values[0].replace(cd.ENU_TAG, cd.EPSG_TAG)
                str_enu_longitude = str_values[1]
                str_enu_latitude = str_values[2]
                str_enu_altitude = str_values[3]
                if not crs_enu_geographic_base_id in self.CRSs:
                    try:
                        crs_enu_geographic_base = CRS(crs_enu_geographic_base_id).to_3d()
                    except:
                        str_error = CRSsTools.__name__ + "." + self.operation.__name__
                        str_error += f'\nFor ENU CRS: {crs_source_enu_id}'
                        str_error += f"\nInvalid string {crs_enu_geographic_base_id} for CRS base"
                        return str_error
                    if not crs_enu_geographic_base.is_geographic:
                        str_error = CRSsTools.__name__ + "." + self.operation.__name__
                        str_error += f'\nFor ENU CRS: {crs_source_enu_id}'
                        str_error += f"\nCRS base: {crs_enu_geographic_base_id} is not geographic"
                        return str_error
                    self.CRSs[crs_enu_geographic_base_id] = crs_enu_geographic_base
                if not crs_source_enu_id in self.CRS_geo3d_id_by_enu_id:
                    self.CRS_geo3d_id_by_enu_id[crs_source_enu_id] = crs_enu_geographic_base_id
                crs_enu_geographic_base = self.CRSs[crs_enu_geographic_base_id]
                crs_enu_ellipsoid = crs_enu_geographic_base.get_geod()
                crs_enu_ellipsoid_string = crs_enu_ellipsoid.initstring
                crs_enu_id = (f"+proj=topocentric {crs_enu_ellipsoid_string} "
                              f"+lon_0={str_enu_longitude} +lat_0={str_enu_latitude} +h_0={str_enu_altitude}")
                crs_enu_geocentric_id = f"+proj=cart {crs_enu_ellipsoid_string}"
                if not crs_source_enu_id in self.CRSOperation_by_enu_id:
                    str_pipeline = f"+proj=pipeline +step {crs_enu_geocentric_id} +step {crs_enu_id}"
                    crs_operation_enu = Transformer.from_pipeline(str_pipeline)
                    self.CRSOperation_by_enu_id[crs_source_enu_id] = crs_operation_enu
            crs_source_id = self.CRS_geo3d_id_by_enu_id[crs_source_enu_id]
            crs_operation_enu = self.CRSOperation_by_enu_id[crs_source_enu_id]
            if points_is_dict:
                for point_id in points:
                    source_fc = points[point_id][0]
                    source_sc = points[point_id][1]
                    source_tc = points[point_id][2]
                    [target_fc, target_sc, target_tc] = crs_operation_enu.transform(source_fc, source_sc, source_tc,
                                                                                    direction=TransformDirection.INVERSE)
                    points[point_id] = [target_fc, target_sc, target_tc]
            elif points_is_list:
                for np in range(len(points)):
                    source_fc = points[np][0]
                    source_sc = points[np][1]
                    source_tc = points[np][2]
                    [target_fc, target_sc, target_tc] = crs_operation_enu.transform(source_fc, source_sc, source_tc,
                                                                                    direction=TransformDirection.INVERSE)
                    points[np] = [target_fc, target_sc, target_tc]
        if crs_source_id == crs_target_id:
            return str_error
        crs_target_enu_id = None
        if cd.ENU_TAG in crs_target_id:
            crs_target_enu_id = crs_target_id
            if not crs_target_enu_id in self.CRS_geo3d_id_by_enu_id:
                str_values = crs_target_enu_id.split(cd.CRS_STRING_SEPARATOR)
                if len(str_values) != 4:
                    str_error = CRSsTools.__name__ + "." + self.operation.__name__
                    str_error += f'\nFor ENU CRS: {crs_target_enu_id}'
                    str_error += (f"\nThere are no two strings separated"
                                  f" by {cd.CRS_STRING_SEPARATOR} in {crs_source_enu_id}")
                    return str_error
                crs_enu_geographic_base_id = str_values[0].replace(cd.ENU_TAG, cd.EPSG_TAG)
                str_enu_longitude = str_values[1]
                str_enu_latitude = str_values[2]
                str_enu_altitude = str_values[3]
                if not crs_enu_geographic_base_id in self.CRSs:
                    try:
                        crs_enu_geographic_base = CRS(crs_enu_geographic_base_id).to_3d()
                    except:
                        str_error = CRSsTools.__name__ + "." + self.operation.__name__
                        str_error += f'\nFor ENU CRS: {crs_target_enu_id}'
                        str_error += f"\nInvalid string {crs_enu_geographic_base_id} for CRS base"
                        return str_error
                    if not crs_enu_geographic_base.is_geographic:
                        str_error = CRSsTools.__name__ + "." + self.operation.__name__
                        str_error += f'\nFor ENU CRS: {crs_target_enu_id}'
                        str_error += f"\nCRS base: {crs_enu_geographic_base_id} is not geographic"
                        return str_error
                    self.CRSs[crs_enu_geographic_base_id] = crs_enu_geographic_base
                if not crs_target_enu_id in self.CRS_geo3d_id_by_enu_id:
                    self.CRS_geo3d_id_by_enu_id[crs_target_enu_id] = crs_enu_geographic_base_id
                crs_enu_geographic_base = self.CRSs[crs_enu_geographic_base_id]
                crs_enu_ellipsoid = crs_enu_geographic_base.get_geod()
                crs_enu_ellipsoid_string = crs_enu_ellipsoid.initstring
                crs_enu_id = (f"+proj=topocentric {crs_enu_ellipsoid_string} "
                              f"+lon_0={str_enu_longitude} +lat_0={str_enu_latitude} +h_0={str_enu_altitude}")
                crs_enu_geocentric_id = f"+proj=cart {crs_enu_ellipsoid_string}"
                if not crs_target_enu_id in self.CRSOperation_by_enu_id:
                    str_pipeline = f"+proj=pipeline +step {crs_enu_geocentric_id} +step {crs_enu_id}"
                    crs_operation_enu = Transformer.from_pipeline(str_pipeline)
                    self.CRSOperation_by_enu_id[crs_target_enu_id] = crs_operation_enu
            crs_target_id = self.CRS_geo3d_id_by_enu_id[crs_target_enu_id]
        if crs_source_id != crs_target_id:
            crs_source = None
            if not crs_source_id in self.CRSs:
                str_error = CRSsTools.__name__ + "." + self.operation.__name__
                str_error += ('\nNot find CRS: {}'.format(crs_source_id))
                return str_error
            crs_source = self.CRSs[crs_source_id]
            crs_target = None
            if not crs_target_id in self.CRSs:
                str_error = CRSsTools.__name__ + "." + self.operation.__name__
                str_error += ('\nNot find CRS: {}'.format(crs_target_id))
                return str_error
            crs_target = self.CRSs[crs_target_id]
            if not crs_source_id in self.CRSOperations:
                # crs_operation = Transformer.from_crs(crs_source_id, crs_target_id, always_xy=True)
                crs_operation = Transformer.from_crs(crs_source, crs_target, always_xy=True)
                self.CRSOperations[crs_source_id] = {}
                self.CRSOperations[crs_source_id][crs_target_id] = crs_operation
            elif not crs_target_id in self.CRSOperations[crs_source_id]:
                # crs_operation = Transformer.from_crs(crs_source_id, crs_target_id, always_xy=True)
                crs_operation = Transformer.from_crs(crs_source, crs_target, always_xy=True)
                self.CRSOperations[crs_source_id][crs_target_id] = crs_operation
            crs_operation = self.CRSOperations[crs_source_id][crs_target_id]
            if points_is_dict:
                for point_id in points:
                    source_fc = points[point_id][0]
                    source_sc = points[point_id][1]
                    source_tc = points[point_id][2]
                    [target_fc, target_sc, target_tc] = crs_operation.transform(source_fc, source_sc, source_tc)
                    points[point_id] = [target_fc, target_sc, target_tc]
            elif points_is_list:
                for np in range(len(points)):
                    source_fc = points[np][0]
                    source_sc = points[np][1]
                    source_tc = points[np][2]
                    [target_fc, target_sc, target_tc] = crs_operation.transform(source_fc, source_sc, source_tc)
                    points[np] = [target_fc, target_sc, target_tc]
        if crs_target_enu_id:
            crs_operation_enu = self.CRSOperation_by_enu_id[crs_target_enu_id]
            if points_is_dict:
                for point_id in points:
                    source_fc = points[point_id][0]
                    source_sc = points[point_id][1]
                    source_tc = points[point_id][2]
                    [target_fc, target_sc, target_tc] = crs_operation_enu.transform(source_fc, source_sc, source_tc,
                                                                                    direction=TransformDirection.FORWARD)
                    points[point_id] = [target_fc, target_sc, target_tc]
            elif points_is_list:
                for np in range(len(points)):
                    source_fc = points[np][0]
                    source_sc = points[np][1]
                    source_tc = points[np][2]
                    [target_fc, target_sc, target_tc] = crs_operation_enu.transform(source_fc, source_sc, source_tc,
                                                                                    direction=TransformDirection.FORWARD)
                    points[np] = [target_fc, target_sc, target_tc]
        if crs_target_is_only_vertical and cd.CRS_OPERATION_FROM_OR_TO_VERTICAL_CRS_GETS_LATITUDE_LONGITUDE_AXIS_ORDER:
            if points_is_dict:
                for point_id in points:
                    fc = points[point_id][0]
                    sc = points[point_id][1]
                    tc = points[point_id][2]
                    points[point_id] = [sc, fc, tc]
            elif points_is_list:
                for np in range(len(points)):
                    fc = points[np][0]
                    sc = points[np][1]
                    tc = points[np][2]
                    points[np] = [sc, fc, tc]
        return str_error

    def point_meridian_convergence_from_ellipsoid_to_projection(self,
                                                                crs_id_projected,
                                                                point):
        str_error = ''
        meridian_convergence = 1.
        str_aux_error, is_target_projected = self.is_projected(crs_id_projected)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.point_meridian_convergence_from_ellipsoid_to_projection.__name__
            str_error += ("\nGetting CRS: {} is projected, error:\n{}".format(crs_id_projected, str_aux_error))
            return str_error, meridian_convergence
        crs_projected = self.CRSs[crs_id_projected]
        p = pyproj.Proj(crs_projected)
        lon = point[0]
        lat = point[1]
        projection_factors = p.get_factors(lon, lat)#, False, True)
        meridian_convergence = projection_factors.meridian_convergence * math.pi / 180.
        return str_error, meridian_convergence

    def point_scale_factor_from_ellipsoid_to_projection(self,
                                                        crs_id_projected,
                                                        point):
        str_error = ''
        scale_factor = 1.
        str_aux_error, is_target_projected = self.is_projected(crs_id_projected)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.point_scale_factor_from_ellipsoid_to_projection.__name__
            str_error += ("\nGetting CRS: {} is projected, error:\n{}".format(crs_id_projected, str_aux_error))
            return str_error, scale_factor
        crs_projected = self.CRSs[crs_id_projected]
        p = pyproj.Proj(crs_projected)
        lon = point[0]
        lat = point[1]
        projection_factors = p.get_factors(lon, lat)#, False, True)
        scale_factor = projection_factors.meridional_scale
        return str_error, scale_factor

    def distance_scale_factor_from_ellipsoid_to_projection(self,
                                                           crs_id_geo2d,
                                                           crs_id_projected,
                                                           source_point,
                                                           target_point): # geodetic_azimuth - projection_azimuth
        str_error = ''
        scale_factor = 1.
        str_aux_error, is_source_geographic = self.is_geographic(crs_id_geo2d)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.distance_scale_factor_from_ellipsoid_to_projection.__name__
            str_error += ("\nGetting CRS: {} is geographic, error:\n{}".format(crs_id_geo2d, str_aux_error))
            return str_error, scale_factor
        str_aux_error, is_target_projected = self.is_projected(crs_id_projected)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.distance_scale_factor_from_ellipsoid_to_projection.__name__
            str_error += ("\nGetting CRS: {} is projected, error:\n{}".format(crs_id_projected, str_aux_error))
            return str_error, scale_factor
        crs_source = self.CRSs[crs_id_geo2d]
        if not is_source_geographic:
            if not crs_source.geodetic_crs:
                str_error = CRSsTools.__name__ + "." + self.distance_scale_factor_from_ellipsoid_to_projection.__name__
                str_error += ("\nCRS: {} must be geographic,".format(crs_id_geo2d))
                return str_error, scale_factor
        if is_source_geographic:
            ellipsoid = crs_source.get_geod()
        else:
            ellipsoid = crs_source.geodetic_crs.get_geod()
        lon1 = source_point[0]
        lat1 = source_point[1]
        lon2 = target_point[0]
        lat2 = target_point[1]
        str_aux_error, azimuth_rad, azimuth_backward_rad, distance = self.geodesic_line_backward(crs_id_geo2d,
                                                                                                 source_point,
                                                                                                 target_point)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.distance_scale_factor_from_ellipsoid_to_projection.__name__
            str_error += ("\nError computing geodesic line bacward:\n{}".format(str_aux_error))
            return str_error, scale_factor
        str_aux_error, lonm, latm = self.geodesic_line_forward(crs_id_geo2d, [lon1, lat1],
                                                               azimuth_rad, distance / 2.)
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.distance_scale_factor_from_ellipsoid_to_projection.__name__
            str_error += ("\nError computing geodesic line forward:\n{}".format(str_aux_error))
            return str_error, scale_factor
        str_aux_error, scale_factor_1 = self.point_scale_factor_from_ellipsoid_to_projection(crs_id_projected,
                                                                                             [lon1, lat1])
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.distance_scale_factor_from_ellipsoid_to_projection.__name__
            str_error += ("\nError computing scale factor for first point:\n{}".format(str_aux_error))
            return str_error, scale_factor
        str_aux_error, scale_factor_2 = self.point_scale_factor_from_ellipsoid_to_projection(crs_id_projected,
                                                                                             [lon2, lat2])
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.distance_scale_factor_from_ellipsoid_to_projection.__name__
            str_error += ("\nError computing scale factor for second point:\n{}".format(str_aux_error))
            return str_error, scale_factor
        str_aux_error, scale_factor_m = self.point_scale_factor_from_ellipsoid_to_projection(crs_id_projected,
                                                                                             [lonm, latm])
        if str_aux_error:
            str_error = CRSsTools.__name__ + "." + self.distance_scale_factor_from_ellipsoid_to_projection.__name__
            str_error += ("\nError computing scale factor for mean point:\n{}".format(str_aux_error))
            return str_error, scale_factor
        scale_factor = 6. / (1. / scale_factor_1 + 4. / scale_factor_m + 1. / scale_factor_2)
        return str_error, scale_factor

    def set_geoid_metadata(self, crs_vertical_id):
        str_error = ""
        if crs_vertical_id in self.geoid_metadata_by_vertical_crs_id:
            return
        if not isinstance(crs_vertical_id, str):
            str_error = ('Vertical CRS id name must be a string.')
            return str_error
        if not cd.EPSG_STRING_PREFIX in crs_vertical_id and not cd.EPSG_DB_LVCRS_TAG in crs_vertical_id:
            str_error = ('Vertical CRS must be contains as authorization name {} or {}.'
                         .format(cd.EPSG_STRING_PREFIX, cd.EPSG_DB_LVCRS_TAG))
            return str_error
        crs_vertical_auth = None
        crs_vertical_code = None
        if cd.EPSG_STRING_PREFIX in crs_vertical_id:
            crs_vertical_auth = cd.EPSG_STRING_PREFIX
            crs_vertical_code = crs_vertical_id.replace(cd.EPSG_STRING_PREFIX, '')
            crs_vertical_auth = crs_vertical_auth.replace(':', '')
        else:
            crs_vertical_auth = cd.EPSG_DB_LVCRS_TAG
            crs_vertical_code = crs_vertical_id.replace(cd.EPSG_DB_LVCRS_TAG, '')
        try:
            crs_vertical_code = int(crs_vertical_code)
        except:
            str_error = ('Invalid Vertical CRS id: {}.'.format(crs_vertical_id))
            return str_error
        if not self.epsg_version in cd.vertical_crs_sql_get_geoid_file_name_by_epsg_version:
            str_error = ('There are no SQL to get Geoid file for EPSG DB version: {}'.format(self.epsg_version))
            return str_error
        sql_get_geoid_file_name = cd.vertical_crs_sql_get_geoid_file_name_by_epsg_version[self.epsg_version]
        if crs_vertical_id.casefold() == (cd.VERTICAL_ELLIPSOID_TAG).casefold():
            str_error = ("Vertical CRS is not based in a Geoid, is: {}".format(crs_vertical_id))
            return str_error
        str_error, vertical_crs_is_only_vertical = self.is_only_vertical(crs_vertical_id)
        if str_error:
            return str_error
        if not vertical_crs_is_only_vertical:
            str_error = ('Vertical CRS id: {} is not only vertical'.format(crs_vertical_id))
            return str_error
        sql_get_geoid_file_name = sql_get_geoid_file_name.replace(cd.sql_get_geoid_file_name_crs_auth_tag,
                                                                  crs_vertical_auth)
        sql_get_geoid_file_name = sql_get_geoid_file_name.replace(cd.sql_get_geoid_file_name_crs_code_tag,
                                                                  str(crs_vertical_code))
        db_cursor = None
        try:
            with sqlite3.connect(self.epsg_db_file_path) as conn:
                db_cursor = conn.cursor()
        except sqlite3.Error as e:
            str_error = ('Database error:\n{}'.format(e))
            return str_error
        try:
            db_cursor.execute(sql_get_geoid_file_name)
        except sqlite3.Error as e:
            str_error = ('Executing sql:\n{}\nDatabase error:\n{}'.format(sql_get_geoid_file_name, e))
            return str_error
        rows = db_cursor.fetchall()  # También puedes usar fetchone() o iterar sobre cursor
        geoid_file_path = None
        for i in range(len(rows)):
            file_name = rows[i][0]
            file_path = os.path.normcase(self.epsg_data_dir + '/' + file_name)
            if os.path.exists(file_path):
                geoid_file_path = file_path
                break
        if geoid_file_path is None:
            str_error = ('Not exists geoid vertical CRS id: {}\nexecuting sql:\n{}\n'.format(crs_vertical_id,
                                                                                             sql_get_geoid_file_name))
            return str_error
        geoid_data_set = None
        try:
            geoid_data_set = gdal.Open(geoid_file_path)
        except Exception as e:
            str_error = 'GDAL Error: ' + e.args[0]
        if not geoid_data_set:
            str_error = ('For vertical CRS id: {} geoid file is not a valid raster data source:\n{}'
                         .format(geoid_file_path))
            geoid_data_set = None
            return str_error
        geoid_columns = geoid_data_set.RasterXSize
        geoid_rows = geoid_data_set.RasterYSize
        geoid_crs = None
        geoid_crs_epsg_code = None
        geoid_vertical_crs_epsg_code = None
        geoid_crs_id = None
        geoid_crs = None
        try:
            geoid_crs = geoid_data_set.GetSpatialRef()
        except Exception as e:
            str_error = 'GDAL Error: ' + e.args[0]
            geoid_data_set = None
            return str_error
        srs_unit = ""
        if geoid_crs: # compound is pending
            srs_as_projjson = ''
            try:
                srs_as_projjson = json.loads(geoid_crs.ExportToPROJJSON())
            except Exception as e:
                str_error = 'GDAL Error: ' + e.args[0]
                geoid_data_set = None
                return str_error
            # srs_as_wkt = self.crs.ExportToPrettyWkt()
            if srs_as_projjson:
                is_compound = False
                try:
                    is_compound = geoid_crs.IsCompound()
                except Exception as e:
                    str_error = 'GDAL Error: ' + e.args[0]
                    geoid_data_set = None
                    return str_error
                if is_compound:
                    str_error, geoid_crs_id, geoid_crs_epsg_code, geoid_vertical_crs_epsg_code =(
                        self.get_compound_crs_from_json(srs_as_projjson))
                    if str_error:
                        geoid_data_set = None
                        return str_error
                else:
                    # print("SRS:")
                    # srs_type = srs_as_projjson["type"]
                    # print(f"  Type: {srs_type}")
                    # name = srs_as_projjson["name"]
                    # print(f"  Name: {name}")
                    if "id" in srs_as_projjson:
                        id = srs_as_projjson["id"]
                        authority = id["authority"]
                        code = id["code"]
                        if authority.casefold() == 'EPSG'.casefold():
                            geoid_crs_id = ("{}:{}".format(authority, str(code)))
                            geoid_crs_epsg_code = code
                        # print(f"  Id: {authority}:{code}")
                    else:
                        if "source_crs" in srs_as_projjson:
                            if "id" in srs_as_projjson["source_crs"]:
                                id = srs_as_projjson["source_crs"]["id"]
                                authority = id["authority"]
                                code = id["code"]
                                if authority.casefold() == 'EPSG'.casefold():
                                    geoid_crs_id = ("{}:{}".format(authority, str(code)))
                                    geoid_crs_epsg_code = code
                    # srs_unit = " " + srs_as_projjson["coordinate_system"]["axis"][0]["unit"]
        if not geoid_crs_id and geoid_crs:
            authority = ''
            try:
                authority = geoid_crs.GetAuthorityName(None)
            except Exception as e:
                str_error = 'GDAL Error: ' + e.args[0]
                geoid_data_set = None
                return str_error
            if authority.casefold() == 'EPSG'.casefold():
                code = ''
                try:
                    code = geoid_crs.GetAuthorityCode(None)
                except Exception as e:
                    str_error = 'GDAL Error: ' + e.args[0]
                    geoid_data_set = None
                    return str_error
                geoid_crs_id = ("{}:{}".format(authority, str(code)))
                geoid_crs_epsg_code = code
        if geoid_crs_id is None:
            str_error = ('No CRS id in geoid data source:\n{}'.format(geoid_file_path))
            geoid_data_set = None
            return str_error
        geoid_geotransform = None
        try:
            geoid_geotransform = geoid_data_set.GetGeoTransform()
        except Exception as e:
            str_error = 'GDAL Error: ' + e.args[0]
            geoid_data_set = None
            return str_error
        if not geoid_geotransform:
            str_error = ('Invalid geotransform in geoid data source:\n{}'.format(geoid_file_path))
            geoid_data_set = None
            return str_error
        geoid_size_fc = abs(geoid_geotransform[1])
        geoid_size_sc = abs(geoid_geotransform[5])
        geoid_grid_size = abs(geoid_size_fc)
        if (abs(geoid_size_sc) > geoid_grid_size):
            geoid_grid_size = abs(self.size_sc)
        if geoid_geotransform[2] == 0 and geoid_geotransform[4] == 0:
            geoid_nw_fc = geoid_geotransform[0]
            geoid_nw_sc = geoid_geotransform[3]
        else:
            geoid_nw_fc = geoid_geotransform[0] - 0.5 * geoid_geotransform[1] - 0.5 * geoid_geotransform[2]
            geoid_nw_sc = geoid_geotransform[3] - 0.5 * geoid_geotransform[4] - 0.5 * geoid_geotransform[5]
        geoid_ne_fc = geoid_geotransform[0] + geoid_columns * geoid_geotransform[1] + 0.0 * geoid_geotransform[2]
        geoid_ne_sc = geoid_geotransform[3] + geoid_columns * geoid_geotransform[4] + 0.0 * geoid_geotransform[5]
        geoid_se_fc = geoid_geotransform[0] + geoid_columns * geoid_geotransform[1] + geoid_rows * geoid_geotransform[2]
        geoid_se_sc = geoid_geotransform[3] + geoid_columns * geoid_geotransform[4] + geoid_rows * geoid_geotransform[5]
        geoid_sw_fc = geoid_geotransform[0] + 0.0 * geoid_geotransform[1] + geoid_rows * geoid_geotransform[2]
        geoid_sw_sc = geoid_geotransform[3] + 0.0 * geoid_geotransform[4] + geoid_rows * geoid_geotransform[5]
        str_error, geoid_crs_is_geographic = self.is_geographic(geoid_crs_id)
        if str_error:
            str_error = ('For vertical CRS id: {}\ngetting if geoid crs id: {} is geographic\nError:\n{}'
                         .format(crs_vertical_id, geoid_crs_id, str_error))
            geoid_data_set = None
            return str_error
        geoid_grid_size_linear = geoid_grid_size
        if geoid_crs_is_geographic:
            fc = (geoid_nw_fc + geoid_ne_fc + geoid_se_fc + geoid_sw_fc) / 4.
            sc = (geoid_nw_sc + geoid_ne_sc + geoid_se_sc + geoid_sw_sc) / 4.
            str_error, gaussian_radius_point_center = self.get_point_ellipsoid_gaussian_radius(geoid_crs_id, fc, sc)
            if str_error:
                str_error = ('For vertical CRS id: {}\ngetting gaussian radius for geoid crs id: {} is geographic\nError:\n{}'
                             .format(crs_vertical_id, geoid_crs_id, str_error))
                geoid_data_set = None
                return str_error
            geoid_grid_size_linear = geoid_grid_size * math.pi / 180. * gaussian_radius_point_center
        geoid_metadata = {}
        geoid_metadata[cd.GEOID_METADATA_FILE_PATH] = geoid_file_path
        geoid_metadata[cd.GEOID_METADATA_CRS_ID] = geoid_crs_id
        geoid_metadata[cd.GEOID_METADATA_GRID_SIZE] = geoid_grid_size
        geoid_metadata[cd.GEOID_METADATA_GRID_SIZE_LINEAR] = geoid_grid_size_linear
        geoid_metadata[cd.GEOID_METADATA_NW_FC] = geoid_nw_fc
        geoid_metadata[cd.GEOID_METADATA_NW_SC] = geoid_nw_sc
        geoid_metadata[cd.GEOID_METADATA_NE_FC] = geoid_ne_fc
        geoid_metadata[cd.GEOID_METADATA_NE_SC] = geoid_ne_sc
        geoid_metadata[cd.GEOID_METADATA_SW_FC] = geoid_sw_fc
        geoid_metadata[cd.GEOID_METADATA_SW_SC] = geoid_sw_sc
        geoid_metadata[cd.GEOID_METADATA_SE_FC] = geoid_se_fc
        geoid_metadata[cd.GEOID_METADATA_SE_SC] = geoid_se_sc
        geoid_metadata[cd.GEOID_METADATA_GEOTRANSFORM] = geoid_geotransform
        self.geoid_metadata_by_vertical_crs_id[crs_vertical_id] = geoid_metadata
        geoid_data_set = None
        return str_error

    def restore_original_epsg_db(self):
        str_error = ''
        epsg_db_backup_file_path = os.path.normcase(self.epsg_data_dir + '/' + Path(self.epsg_db_file_path).stem
                                                    + '_original' + Path(self.epsg_db_file_path).suffix)
        if not os.path.exists(epsg_db_backup_file_path):
            return str_error
        command = ("copy \"{}\" \"{}\"".format(epsg_db_backup_file_path, self.epsg_db_file_path))  # Replace with your command
        ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f"/c {command}", None
                                                , 0)  # 1 = SW_SHOWNORMAL (shows window), 0 = SW_HIDE (hides window)
        # if os.path.exists(self.epsg_db_file_path):
        #     command = ("del /f \"{}\"".format(epsg_db_backup_file_path))  # Replace with your command
        #     ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", f"/c {command}", None
        #                                         , 0)  # 1 = SW_SHOWNORMAL (shows window), 0 = SW_HIDE (hides window)
        time.sleep(1)
        if os.path.exists(self.json_data_file_path):
            os.remove(self.json_data_file_path)
            if os.path.exists(self.json_data_file_path):
                str_error = ("Error removing file:\n{}".format(self.json_data_file_path))
                return str_error
        # try:
        #     self.initialize()
        # except Exception as e:
        #     str_error = ("Error initializing CRSsTools:\n{e}")
        return str_error
