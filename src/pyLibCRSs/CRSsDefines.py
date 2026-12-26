# authors:
# David Hernandez Lopez, david.hernandez@uclm.es

import os

CRS_GEODETIC_3D_DEFAULT = "EPSG:4937"
CRS_GEODETIC_2D_DEFAULT = "EPSG:4258"
CRS_ECEF_DEFAULT = "EPSG:4936"
CRS_PROJECTED_DEFAULT = "EPSG:25830"
CRS_VERTICAL_DEFAULT = "EPSG:5782"

CRS_GEODETIC_3D_CANARY_ISLANDS_DEFAULT = "EPSG:4080"
CRS_GEODETIC_2D_CANARY_ISLANDS_DEFAULT = "EPSG:4081"
CRS_ECEF_CANARY_ISLANDS_DEFAULT = "EPSG:4079"
CRS_PROJECTED_CANARY_ISLANDS_DEFAULT = "EPSG:4083"
CRS_VERTICAL_CANARY_ISLANDS_DEFAULT = "EPSG:9397"

CRS_GEODETIC_3D_OTL_DEFAULT = "EPSG:8254"
CRS_GEODETIC_2D_OTL_DEFAULT = "EPSG:8255"
CRS_ECEF_OTL_DEFAULT = "EPSG:8253"
CRS_PROJECTED_OTL_DEFAULT = "EPSG:2952"
CRS_VERTICAL_OTL_DEFAULT = "EPSG:9245"

PYPROJ_EPSG_VERSION_TAG = 'EPSG.VERSION'
NO_EPSG_CODE = -1
EPSG_STRING_PREFIX = "EPSG:"
EPSG_TAG = "EPSG"
ENU_TAG = "ENU"
ENU_SUFFIX_FILES_TAG = "TOPOCENTRIC"
CRS_STRING_SEPARATOR = ";"
ANGULAR_COORDINATES_ACCURACY = 9
LINEAR_COORDINATES_ACCURACY = 4
VERTICAL_ELLIPSOID_TAG = "Ellipsoid"
JSON_DATA_FILE_BASE_NAME = "proj"
JSON_DATA_FILE_BASE_NAME_PROJ_VERSION_TAG = "_v"
JSON_DATA_FILE_BASE_NAME_EPSG_DATABASE_VERSION_TAG = "_epsg_"
LATITUDE_LABEL = "Latitude"
LONGITUDE_LABEL = "Longitude"
ORTHOMETRIC_HEIGHT_LABEL = "Orthometric Height"
ELLIPSOIDAL_HEIGHT_LABEL = "Ellipsoidal Height"
ENU_UP_HEIGHT_LABEL = "ENU Up Height"
X_PROJECTION_LABEL = "X Projection"
Y_PROJECTION_LABEL = "Y Projection"
X_ECEF_LABEL = "X ECEF"
Y_ECEF_LABEL = "Y ECEF"
Z_ECEF_LABEL = "Z ECEF"
NO_COORDINATE_LABEL = "No value"
CRS_LABEL = "CRS"
CRS_GEODETIC_3D_LABEL = "GEODETIC 3D"
CRS_GEODETIC_2D_LABEL = "GEODETIC 2D"
CRS_ECEF_LABEL = "ECEF"
CRS_VERTICAL_LABEL = "VERTICAL"
CRS_PROJECTED_LABEL = "PROJECTED"
CRS_DIFFERENTIAL_2D_3D_LINEAL_INCREMENT = 100.0 # 1.5 10-5
CRS_DIFFERENTIAL_H_INCREMENT = 0.1 # 1.5 10-5, aprox a 6600 m height
CRS_CONSTANT_JACOBI_SPHERE_RADIUS = 6378137.0
CRS_OPERATION_FROM_OR_TO_VERTICAL_CRS_GETS_LATITUDE_LONGITUDE_AXIS_ORDER = True
LEAST_SQUARES_ADJUSTMENT_CRS_TYPE = CRS_GEODETIC_3D_LABEL
LEAST_SQUARES_ADJUSTMENT_H_CRS_TYPE = CRS_PROJECTED_LABEL
LEAST_SQUARES_ADJUSTMENT_V_CRS_TYPE = CRS_VERTICAL_LABEL
QGIS_CRS_TYPE = CRS_PROJECTED_LABEL
GEOID_FULL_PRECISION_CODE = -1
GEOID_CENTIMETER_PRECISION_CODE = 2
GEOID_MILLIMETER_PRECISION_CODE = 3
CRSTOOLS_COMPOUNT_WKT_TAG = "COMPD_CS"
CRSTOOLS_COMPOUNT_WKT_HORIZONTAL_CRS_TAG = "PROJCS"
CRSTOOLS_COMPOUNT_WKT_VERTICAL_CRS_TAG = "VERT_CS"
GDAL_CRS_AS_JSON_SCHEMA_TAG = '$schema'
GDAL_CRS_AS_JSON_COMPONENTS_TAG = 'components'
GDAL_CRS_AS_JSON_COMPONENT_CRS_TYPE_TAG = 'type'
GDAL_CRS_AS_JSON_COMPONENT_CRS_TYPE_VERTICAL = 'VerticalCRS'
GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_TAG = 'id'
GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_AUTHORITY_TAG = 'authority'
GDAL_CRS_AS_JSON_COMPONENT_CRS_ID_CODE_TAG = 'code'
GEOID_DEFLECTION_INTERPOLATION_METHOD_BICUBIC = 'bicubic'
GEOID_DEFLECTION_INTERPOLATION_METHOD_BILINEAR = 'bilinear'
GEOID_DEFLECTION_INTERPOLATION_METHOD_DEFAULT = GEOID_DEFLECTION_INTERPOLATION_METHOD_BILINEAR
ELLIPSOID_DIFFERENTIAL_DISTANCE = 100.

EPSG_DB_LVCRS_TAG = "ACME"
EPSG_DB_LVCRS_PREFIX = "ACME:"
EPSG_DB_LVCRS_TEMPLATE_SQL_AUTH_NAME_TAG = '#LVCRS_AUTH_NAME_TAG#'
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_CODE_TAG = '#LVCRS_DATUM_CODE_TAG#' # 1001
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_CODE_FIRST_VALUE = '1001'
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_NAME_TAG = '#LVCRS_NAME_TAG#' # Gran Canaria - La Aldea Del Risco
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_DATE_TAG = '#LVCRS_DATUM_DATE_TAG#' # 2026-11-30
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_CODE_TAG = '#LVCRS_CODE_TAG#' # 5001
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_CODE_FIRST_VALUE = '5001'
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_CODE_TAG = '#LVCRS_EXTENT_CODE_TAG#' # 2001
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_CODE_FIRST_VALUE = '2001'
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LAT_TAG = '#LVCRS_EXTENT_MIN_LAT_TAG#' # 27.9630661259580968,28.0549718125939087,-15.8289989298414380,-15.7002529997821494
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LAT_TAG = '#LVCRS_EXTENT_MAX_LAT_TAG#' # 27.9630661259580968,28.0549718125939087,-15.8289989298414380,-15.7002529997821494
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LON_TAG = '#LVCRS_EXTENT_MIN_LON_TAG#' # 27.9630661259580968,28.0549718125939087,-15.8289989298414380,-15.7002529997821494
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LON_TAG = '#LVCRS_EXTENT_MAX_LON_TAG#' # 27.9630661259580968,28.0549718125939087,-15.8289989298414380,-15.7002529997821494
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_SCOPE_CODE_TAG = '#LVCRS_SCOPE_CODE_TAG#' # 3001
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_SCOPE_CODE_FIRST_VALUE = '3001'
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_VERTICAL_CRS_CODE_TAG = '#LVCRS_USAGE_VCRS_CODE_TAG#' # 4001
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_VERTICAL_CRS_FIRST_VALUE = '4001'
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GRID_TRANSFORMATION_CODE_TAG = '#LVCRS_GRID_TRANSFORMATION_CODE_TAG#' # 9001
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GRID_TRANSFORMATION_CODE_FIRST_VALUE = '9001'
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO3D_EPSG_CODE_TAG = '#LVCRS_GEO3D_EPSG_CODE_TAG#' # 4080
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_ACCURACY_TAG = '#LVCRS_ACCURACY_TAG#' # 0.02
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEOID_FILE_NAME_TAG = '#LVCRS_GEOID_FILE_NAME_TAG#' # LaAldeaDelRisco_4080_Geoid.tif
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO2D_EPSG_CODE_TAG = '#LVCRS_GEO2D_EPSG_CODE_TAG#' # 4081
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_GRID_TRANSFORMATION_FIRST_VALUE = '6001'
EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_GRID_TRANSFORMATION_CODE_TAG = '#LVCRS_USAGE_GRID_TRANSFORMATION_CODE_TAG#' # 4002
local_vertical_crs_template_sql_by_epsg_version = {}
local_vertical_crs_template_sql_by_epsg_version['v12.004'] = os.path.normcase(
    os.path.join(os.path.dirname(__file__), 'templateLocalVerticalCRS_1.sql'))
local_vertical_crs_template_sql_by_epsg_version['v12.013'] = os.path.normcase(
    os.path.join(os.path.dirname(__file__), 'templateLocalVerticalCRS_1.sql'))
local_vertical_crs_template_sql_tags_by_epsg_version = {}
local_vertical_crs_template_sql_tags = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_AUTH_NAME_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_AUTH_NAME_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_AUTH_NAME_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_CODE_TAG]['value'] = EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_CODE_FIRST_VALUE
sql_get_vertical_datum_code = ('select max(code) from vertical_datum where auth_name = \'{}\''.format(EPSG_DB_LVCRS_TAG))
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_CODE_TAG]['sql_get_value'] = sql_get_vertical_datum_code
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_NAME_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_NAME_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_NAME_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_DATE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_DATE_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_DATUM_DATE_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_CODE_TAG]['value'] = EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_CODE_FIRST_VALUE
sql_get_vertical_crs_code = ('select max(code) from vertical_crs where auth_name = \'{}\''.format(EPSG_DB_LVCRS_TAG))
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_CODE_TAG]['sql_get_value'] = sql_get_vertical_crs_code
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_CODE_TAG]['value'] = EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_CODE_FIRST_VALUE
sql_get_extent_code = ('select max(code) from extent where auth_name = \'{}\''.format(EPSG_DB_LVCRS_TAG))
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_CODE_TAG]['sql_get_value'] = sql_get_extent_code
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LAT_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LAT_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LAT_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LAT_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LAT_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LAT_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LON_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LON_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MIN_LON_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LON_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LON_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_EXTENT_MAX_LON_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_SCOPE_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_SCOPE_CODE_TAG]['value'] = EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_SCOPE_CODE_FIRST_VALUE
sql_get_scope_code = ('select max(code) from scope where auth_name = \'{}\''.format(EPSG_DB_LVCRS_TAG))
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_SCOPE_CODE_TAG]['sql_get_value'] = sql_get_scope_code
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_VERTICAL_CRS_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_VERTICAL_CRS_CODE_TAG]['value'] = EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_VERTICAL_CRS_FIRST_VALUE
sql_get_usage_vertical_crs_code = ('select max(code) from usage where auth_name = \'{}\' and object_table_name = \'vertical_crs\''.format(EPSG_DB_LVCRS_TAG))
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_VERTICAL_CRS_CODE_TAG]['sql_get_value'] = sql_get_usage_vertical_crs_code
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GRID_TRANSFORMATION_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GRID_TRANSFORMATION_CODE_TAG]['value'] = EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GRID_TRANSFORMATION_CODE_FIRST_VALUE
sql_get_grid_transformation_code = ('select max(code) from grid_transformation where auth_name = \'{}\''.format(EPSG_DB_LVCRS_TAG))
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GRID_TRANSFORMATION_CODE_TAG]['sql_get_value'] = sql_get_grid_transformation_code
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO3D_EPSG_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO3D_EPSG_CODE_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO3D_EPSG_CODE_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_ACCURACY_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_ACCURACY_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_ACCURACY_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEOID_FILE_NAME_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEOID_FILE_NAME_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEOID_FILE_NAME_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO2D_EPSG_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO2D_EPSG_CODE_TAG]['value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_GEO2D_EPSG_CODE_TAG]['sql_get_value'] = None
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_GRID_TRANSFORMATION_CODE_TAG] = {}
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_GRID_TRANSFORMATION_CODE_TAG]['value'] = str(int(EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_GRID_TRANSFORMATION_FIRST_VALUE) + 1)
sql_get_usage_grid_transformation_code = ('select max(code) from usage where auth_name = \'{}\' and object_table_name = \'grid_transformation\''.format(EPSG_DB_LVCRS_TAG))
local_vertical_crs_template_sql_tags[EPSG_DB_LVCRS_TEMPLATE_SQL_LVCRS_USAGE_GRID_TRANSFORMATION_CODE_TAG]['sql_get_value'] = sql_get_usage_grid_transformation_code
local_vertical_crs_template_sql_tags_by_epsg_version['v12.004'] = local_vertical_crs_template_sql_tags
local_vertical_crs_template_sql_tags_by_epsg_version['v12.013'] = local_vertical_crs_template_sql_tags
sql_get_geoid_file_name_crs_auth_tag = "#crs_auth_tag#"
sql_get_geoid_file_name_crs_code_tag = "#crs_code_tag#"
sql_get_geoid_file_name = ("select proj_grid_name from grid_alternatives where original_grid_name "
                           "= (select grid_name from grid_transformation where target_crs_auth_name "
                           "= '{}' and target_crs_code = {})".format(sql_get_geoid_file_name_crs_auth_tag,
                                                                     sql_get_geoid_file_name_crs_code_tag))
vertical_crs_sql_get_geoid_file_name_by_epsg_version = {}
vertical_crs_sql_get_geoid_file_name_by_epsg_version['v12.004'] = sql_get_geoid_file_name
vertical_crs_sql_get_geoid_file_name_by_epsg_version['v12.013'] = sql_get_geoid_file_name
GEOID_METADATA_FILE_PATH = "file_path"
GEOID_METADATA_CRS_ID = "crs_id"
GEOID_METADATA_GRID_SIZE = "grid_size"
GEOID_METADATA_NW_FC = "nw_fc"
GEOID_METADATA_NW_SC = "nw_sc"
GEOID_METADATA_NE_FC = "ne_fc"
GEOID_METADATA_NE_SC = "ne_sc"
GEOID_METADATA_SW_FC = "sw_fc"
GEOID_METADATA_SW_SC = "sw_sc"
GEOID_METADATA_SE_FC = "se_fc"
GEOID_METADATA_SE_SC = "se_sc"
GEOID_METADATA_GEOTRANSFORM = "geotransform"
GEOID_METADATA_GRID_SIZE_LINEAR = "grid_size_linear"

