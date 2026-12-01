BEGIN TRANSACTION;

INSERT INTO "vertical_datum" (
    auth_name, code, name, description, publication_date, deprecated
) VALUES (
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_DATUM_CODE_TAG#', '#LVCRS_NAME_TAG#', 'Local Engineenring Datum', 
    '#LVCRS_DATUM_DATE_TAG#', 0
);

INSERT INTO "vertical_crs" (
    auth_name, code, name, description, 
    coordinate_system_auth_name, coordinate_system_code, 
    datum_auth_name, datum_code, deprecated
) VALUES (
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_CODE_TAG#', '#LVCRS_NAME_TAG#', 'Local Orthometric Height for Engineering',
    'EPSG', '6499',
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_DATUM_CODE_TAG#', 0
);

INSERT INTO "extent" (
    auth_name, code, name, description, 
    south_lat, north_lat, west_lon, east_lon, deprecated
) VALUES (
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_EXTENT_CODE_TAG#', '#LVCRS_NAME_TAG#', 'Extent',
    #LVCRS_EXTENT_MIN_LAT_TAG#,#LVCRS_EXTENT_MAX_LAT_TAG#,#LVCRS_EXTENT_MIN_LON_TAG#,#LVCRS_EXTENT_MAX_LON_TAG#, 0
);

INSERT INTO "scope" (
    auth_name, code, scope, deprecated
) VALUES (
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_SCOPE_CODE_TAG#', 'Engineering.', 0
);

INSERT INTO "usage" (
    auth_name, code, object_table_name, object_auth_name, object_code, 
    extent_auth_name, extent_code, scope_auth_name, scope_code
) VALUES (
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_USAGE_VCRS_CODE_TAG#', 'vertical_crs', '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_CODE_TAG#',
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_EXTENT_CODE_TAG#', '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_SCOPE_CODE_TAG#'
);

INSERT INTO "grid_transformation" (
    auth_name, code, name, description,
    method_auth_name, method_code, method_name,
    source_crs_auth_name, source_crs_code,
    target_crs_auth_name, target_crs_code,
    accuracy,
    grid_param_auth_name, grid_param_code, grid_param_name, grid_name,
    interpolation_crs_auth_name, interpolation_crs_code,
    operation_version, deprecated
) VALUES (
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_GRID_TRANSFORMATION_CODE_TAG#', '#LVCRS_NAME_TAG#', 'Geoid Ondulacion from GeoTIFF',
    'EPSG', '1123', 'Geographic3D to GravityRelatedHeight (US .gtx)', 
    'EPSG', '#LVCRS_GEO3D_EPSG_CODE_TAG#',
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_CODE_TAG#',
    #LVCRS_ACCURACY_TAG#,
    'EPSG', '8666', 'Geoid (height correction) model file', '#LVCRS_GEOID_FILE_NAME_TAG#',
    'EPSG', '#LVCRS_GEO2D_EPSG_CODE_TAG#',
    'v1.0', 0
);

INSERT INTO "usage" (
    auth_name, code, object_table_name, object_auth_name, object_code, 
    extent_auth_name, extent_code, scope_auth_name, scope_code
) VALUES (
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_USAGE_GRID_TRANSFORMATION_CODE_TAG#', 'grid_transformation', '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_GRID_TRANSFORMATION_CODE_TAG#',
    '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_EXTENT_CODE_TAG#', '#LVCRS_AUTH_NAME_TAG#', '#LVCRS_SCOPE_CODE_TAG#'
);

INSERT INTO "grid_alternatives" (
    original_grid_name, proj_grid_name, old_proj_grid_name,
    proj_grid_format, proj_method, inverse_direction,
    package_name, url, direct_download, open_license, directory
) VALUES (
    '#LVCRS_GEOID_FILE_NAME_TAG#',
    '#LVCRS_GEOID_FILE_NAME_TAG#',
    NULL,
    'GTiff',
    'geoid_like',
    0,
    NULL, NULL, NULL, NULL, NULL
);

COMMIT;
