CREATE TABLE data_petambak(
data_petambak_id SERIAL PRIMARY KEY,
nama VARCHAR(30) NOT NULL,
no_telepon VARCHAR(16) NOT NULL,
username VARCHAR(20) NOT NULL UNIQUE,
password VARCHAR(8) NOT NULL
);

CREATE TABLE data_customer(
data_customer_id SERIAL PRIMARY KEY,
nama VARCHAR(30) NOT NULL,
no_telepon VARCHAR(16) NOT NULL,
username VARCHAR(20) NOT NULL UNIQUE,
password VARCHAR(8) NOT NULL
);

CREATE TABLE data_pembayaran(
data_pembayaran_id SERIAL PRIMARY KEY,
metode_pembayaran VARCHAR(10) NOT NULL,
data_petambak_id INTEGER REFERENCES data_petambak(data_petambak_id),
data_customer_id INTEGER REFERENCES data_customer(data_customer_id)
);

CREATE TABLE jalan(
jalan_id SERIAL PRIMARY KEY,
nama_jalan VARCHAR(50) NOT NULL
);

CREATE TABLE kecamatan(
kecamatan_id SERIAL PRIMARY KEY,
nama_kecamatan VARCHAR(50) NOT NULL,
jalan_id INTEGER REFERENCES jalan(jalan_id)
);

CREATE TABLE kabupaten(
kabupaten_id SERIAL PRIMARY KEY,
nama_kabupaten VARCHAR(50) NOT NULL,
kecamatan_id INTEGER REFERENCES kecamatan(kecamatan_id)
);

CREATE TABLE data_pengiriman(
data_pengiriman_id SERIAL PRIMARY KEY,
tanggal_pengiriman DATE NOT NULL,
is_delete BOOL NOT NULL,
data_pembayaran_id INTEGER REFERENCES data_pembayaran(data_pembayaran_id),
kecamatan_id INTEGER REFERENCES kecamatan(kecamatan_id)
);

CREATE TABLE data_stok_udang(
data_stok_udang_id SERIAL PRIMARY KEY,
ukuran INTEGER NOT NULL,
jumlah NUMERIC NOT NULL,
harga INTEGER NOT NULL,
is_delete BOOL NOT NULL
);

CREATE TABLE data_detail_pembayaran(
data_detail_pembayaran_id SERIAL PRIMARY KEY,
jumlah INTEGER NOT NULL,
harga_beli INTEGER NOT NULL,
tanggal_pembayaran DATE NOT NULL,
data_pembayaran_id INTEGER REFERENCES data_pembayaran(data_pembayaran_id),
data_stok_udang_id INTEGER REFERENCES data_stok_udang(data_stok_udang_id)
);

-- ----------------------------------------------------------------------
-- DATA INSERTS
-- ----------------------------------------------------------------------

insert into data_petambak(nama, no_telepon, username, password)
values ('Ahmad', '082123546987', 'ahmad123','Ahmad123');

insert into data_customer(nama, no_telepon, username, password)
values 
	('Raina', '081377902543', 'Ra1na', 'raina123'),
    ('Andi', '084628376154', '4ndi', 'andi123'),
	('Intan', '087653923546', '1ntan', 'intan123');

insert into jalan(nama_jalan)
values ('Mataram');

insert into kecamatan(nama_kecamatan, jalan_id)
values ('Puger', 1);

insert into kabupaten(nama_kabupaten, kecamatan_id)
values ('Jember', 1);

insert into data_pembayaran(metode_pembayaran, data_petambak_id, data_customer_id)
values 
	('transfer', 1, 1), 
	('cash', 1, 2),     
	('transfer', 1, 3); 

insert into data_stok_udang(ukuran, jumlah, harga, is_delete)
values (60, 1000, 135000, false);

insert into data_detail_pembayaran(jumlah, harga_beli, tanggal_pembayaran, data_pembayaran_id, data_stok_udang_id)
values (20, 135000, '2025-03-25', 1, 1), (30, 135000, '2025-04-04', 1, 1), (5, 135000, '2025-05-05', 1, 1);

insert into data_pengiriman(tanggal_pengiriman, is_delete, data_pembayaran_id, kecamatan_id)
values ('2025-03-17', False, 1, 1), ('2025-04-10', False, 1, 1), ('2025-05-07', False, 1, 1);

select * from data_pembayaran;
select * from data_detail_pembayaran;