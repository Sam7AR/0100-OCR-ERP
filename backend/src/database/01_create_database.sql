-- ============================================================================
-- OCR-0100 : Base de datos relacional
-- Diagrama E-R (notación patas de gallo)
-- Motor: MySQL 8.0+
-- Codificación: utf8mb4
--
-- Ejecución:
--   mysql -u root -p < sql/01_create_database.sql
-- ============================================================================

DROP DATABASE IF EXISTS ocr_0100;
CREATE DATABASE ocr_0100
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE ocr_0100;

-- ============================================================================
-- PAÍS
-- ============================================================================
CREATE TABLE pais (
    id     INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre VARCHAR(150)  NULL,
    PRIMARY KEY (id)
) ENGINE = InnoDB;

-- ============================================================================
-- ESTADO
-- ============================================================================
CREATE TABLE estado (
    id      INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_pais INT UNSIGNED NULL,
    nombre  VARCHAR(150)  NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_estado_pais
        FOREIGN KEY (id_pais) REFERENCES pais (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE = InnoDB;

-- ============================================================================
-- CIUDAD
-- ============================================================================
CREATE TABLE ciudad (
    id        INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_estado INT UNSIGNED NULL,
    nombre    VARCHAR(150)  NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_ciudad_estado
        FOREIGN KEY (id_estado) REFERENCES estado (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE = InnoDB;

-- ============================================================================
-- PROVEEDOR
-- ============================================================================
CREATE TABLE proveedor (
    id        INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre    VARCHAR(150)  NULL,
    rif       VARCHAR(20)   NOT NULL,
    id_pais   INT UNSIGNED NULL,
    id_estado INT UNSIGNED NULL,
    id_ciudad INT UNSIGNED NULL,
    telefono  VARCHAR(30)   NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_proveedor_rif (rif),
    CONSTRAINT fk_proveedor_pais
        FOREIGN KEY (id_pais) REFERENCES pais (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_proveedor_estado
        FOREIGN KEY (id_estado) REFERENCES estado (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_proveedor_ciudad
        FOREIGN KEY (id_ciudad) REFERENCES ciudad (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE = InnoDB;

-- ============================================================================
-- FACTURA
-- ============================================================================
CREATE TABLE factura (
    id           INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_proveedor INT UNSIGNED NOT NULL,
    nro          VARCHAR(50)  NOT NULL,
    fecha        DATE         NOT NULL,
    total        DECIMAL(12,2) NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_factura_proveedor_nro (id_proveedor, nro),
    CONSTRAINT fk_factura_proveedor
        FOREIGN KEY (id_proveedor) REFERENCES proveedor (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE = InnoDB;

-- ============================================================================
-- DETALLE_FACTURA
-- ============================================================================
CREATE TABLE detalle_factura (
    id_detalle_fact INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_factura      INT UNSIGNED NULL,
    id_renglon      INT UNSIGNED NULL,
    producto        VARCHAR(150)  NULL,
    cantidad        INT UNSIGNED NULL,
    precio_u        DECIMAL(12,2) NOT NULL,
    PRIMARY KEY (id_detalle_fact),
    CONSTRAINT fk_detalle_factura_factura
        FOREIGN KEY (id_factura) REFERENCES factura (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE = InnoDB;

-- ============================================================================
-- PROYECTO
-- ============================================================================
CREATE TABLE proyecto (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
    nombre      VARCHAR(150) NULL,
    id_pais     INT UNSIGNED NULL,
    id_estado   INT UNSIGNED NULL,
    id_ciudad   INT UNSIGNED NULL,
    descripcion TEXT         NULL,
    encargado   VARCHAR(150) NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_proyecto_pais
        FOREIGN KEY (id_pais) REFERENCES pais (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_proyecto_estado
        FOREIGN KEY (id_estado) REFERENCES estado (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_proyecto_ciudad
        FOREIGN KEY (id_ciudad) REFERENCES ciudad (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE = InnoDB;

-- ============================================================================
-- DETALLE_PROYECTO
-- ============================================================================
CREATE TABLE detalle_proyecto (
    id          INT UNSIGNED NOT NULL AUTO_INCREMENT,
    id_proyecto INT UNSIGNED NULL,
    id_detalle  INT UNSIGNED NULL,
    cantidad    INT UNSIGNED NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_detalle_proyecto_proyecto
        FOREIGN KEY (id_proyecto) REFERENCES proyecto (id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    CONSTRAINT fk_detalle_proyecto_detalle_factura
        FOREIGN KEY (id_detalle) REFERENCES detalle_factura (id_detalle_fact)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE = InnoDB;
