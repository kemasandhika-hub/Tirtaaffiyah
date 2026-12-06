import streamlit as st

st.set_page_config(
    page_title="Tirta Affiyah",
    page_icon="💧",
    layout="wide"
)

col_logo, col_judul = st.columns([1, 4])

with col_logo:
    st.image(
        "Logo Tirta Affiyah.jpg",
        width=200
    )

with col_judul:
    st.title("Dashboard Tirta Affiyah")
    st.subheader("Distributor Air Mineral")
st.subheader("Selamat Datang")

# Sidebar
menu = st.sidebar.selectbox(
    "Menu",
    [
        "Dashboard",
        "Produk",
        "Penjualan",
        "Pembelian",
        "Laporan"
    ]
)

if menu == "Dashboard":

    import sqlite3
    import pandas as pd

    conn = sqlite3.connect("tirta_affiyah.db")

    produk_df = pd.read_sql(
        "SELECT * FROM produk",
        conn
    )

    penjualan_df = pd.read_sql("""
        SELECT
            p.nama_produk,
            p.harga_beli,
            p.harga_jual,
            j.qty
        FROM penjualan j
        JOIN produk p
        ON j.produk_id = p.id
    """, conn)

    conn.close()

    jumlah_produk = len(produk_df)

    total_stok = produk_df["stok"].sum()

    if len(penjualan_df) > 0:

        penjualan_df["omzet"] = (
            penjualan_df["harga_jual"]
            * penjualan_df["qty"]
        )

        penjualan_df["profit"] = (
            (penjualan_df["harga_jual"]
            - penjualan_df["harga_beli"])
            * penjualan_df["qty"]
        )

        total_omzet = penjualan_df["omzet"].sum()
        total_profit = penjualan_df["profit"].sum()

    else:

        total_omzet = 0
        total_profit = 0

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Omzet",
            f"Rp {total_omzet:,.0f}"
        )

    with col2:
        st.metric(
            "Profit",
            f"Rp {total_profit:,.0f}"
        )

    with col3:
        st.metric(
            "Jumlah Produk",
            jumlah_produk
        )

    with col4:
        st.metric(
            "Total Stok",
            total_stok
        )

    st.success(
        "Dashboard real-time aktif"
    )

    st.info(
        "Selamat datang di Dashboard Tirta Affiyah"
    )
    st.subheader("🚨 Stok Menipis")

    stok_minim = produk_df[
        produk_df["stok"] <= 10
    ]

    if len(stok_minim) > 0:

        st.error(
            f"Terdapat {len(stok_minim)} produk dengan stok rendah"
        )

        st.dataframe(
            stok_minim[
                ["nama_produk", "stok"]
            ],
            use_container_width=True
        )

    else:

        st.success(
            "✅ Semua stok aman"
        )
    conn = sqlite3.connect("tirta_affiyah.db")

    st.subheader("🏆 Top 5 Produk Terlaris")

    top_produk = pd.read_sql("""
    SELECT
        p.nama_produk,
        SUM(j.qty) AS total_terjual
    FROM penjualan j
    JOIN produk p
    ON j.produk_id = p.id
    GROUP BY p.nama_produk
    ORDER BY total_terjual DESC
    LIMIT 5
    """, conn)

    st.dataframe(
        top_produk,
        use_container_width=True
    )

    conn.close()
elif menu == "Produk":

    import sqlite3
    import pandas as pd

    st.header("Master Produk")

    conn = sqlite3.connect("tirta_affiyah.db")

    nama_produk = st.text_input("Nama Produk")

    harga_beli = st.number_input(
        "Harga Beli",
        min_value=0
    )

    harga_jual = st.number_input(
        "Harga Jual",
        min_value=0
    )

    if st.button("Simpan Produk"):

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO produk
            (nama_produk,harga_beli,harga_jual)
            VALUES (?,?,?)
            """,
            (
                nama_produk,
                harga_beli,
                harga_jual
            )
        )

        conn.commit()

        st.success("Produk berhasil disimpan")

    df = pd.read_sql(
        "SELECT * FROM produk",
        conn
    )

    df = df.rename(columns={
        "id": "ID",
        "nama_produk": "Nama Produk",
        "harga_beli": "Harga Beli",
        "harga_jual": "Harga Jual",
        "stok": "Stok"
    })

    st.subheader("Daftar Produk")

    cari_produk = st.text_input(
        "🔍 Cari Produk"
    )

    if cari_produk:

        df_tampil = df[
            df["Nama Produk"].str.contains(
                cari_produk,
                case=False,
                na=False
            )
        ]

    else:

        df_tampil = df

    st.dataframe(
        df_tampil,
        use_container_width=True
    )

    conn.close()
elif menu == "Penjualan":

    import sqlite3
    import pandas as pd
    from datetime import date

    st.header("Input Penjualan")

    conn = sqlite3.connect("tirta_affiyah.db")

    produk_df = pd.read_sql(
        "SELECT * FROM produk",
        conn
    )

    produk_pilihan = st.selectbox(
        "Pilih Produk",
        produk_df["nama_produk"]
    )

    qty = st.number_input(
    "Jumlah Terjual",
    min_value=1,
    value=1
    )

    tanggal_penjualan = st.date_input(
    "Tanggal Penjualan"
    )

    if st.button("Simpan Penjualan"):

        data_produk = produk_df[
            produk_df["nama_produk"] == produk_pilihan
        ]

        produk_id = data_produk["id"].iloc[0]
        stok_sekarang = data_produk["stok"].iloc[0]

        if qty > stok_sekarang:

            st.error(
                f"Stok tidak cukup! Stok tersedia: {stok_sekarang}"
            )

        else:

            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO penjualan
                (tanggal, produk_id, qty)
                VALUES (?, ?, ?)
                """,
                (
                    str(tanggal_penjualan),
                    int(produk_id),
                    qty
                )
            )

            cursor.execute(
                """
                UPDATE produk
                SET stok = stok - ?
                WHERE id = ?
                """,
                (
                    qty,
                    int(produk_id)
                )
            )

            conn.commit()

            st.success(
                f"Penjualan {qty} unit berhasil disimpan"
            )

    conn.close()

elif menu == "Pembelian":

    import sqlite3
    import pandas as pd
    from datetime import date

    st.header("Input Pembelian")

    conn = sqlite3.connect("tirta_affiyah.db")

    produk_df = pd.read_sql(
        "SELECT * FROM produk",
        conn
    )

    produk_pilihan = st.selectbox(
        "Pilih Produk",
        produk_df["nama_produk"]
    )

    qty = st.number_input(
    "Jumlah Masuk",
    min_value=1,
    value=1
    )

    tanggal_pembelian = st.date_input(
    "Tanggal Pembelian"
    )

    if st.button("Simpan Pembelian"):

        produk_id = produk_df[
            produk_df["nama_produk"] == produk_pilihan
        ]["id"].iloc[0]

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO pembelian
            (tanggal, produk_id, qty)
            VALUES (?, ?, ?)
            """,
            (
                str(tanggal_pembelian),
                int(produk_id),
                qty
            )
        )

        cursor.execute(
            """
            UPDATE produk
            SET stok = stok + ?
            WHERE id = ?
            """,
            (
                qty,
                int(produk_id)
            )
        )

        conn.commit()

        st.success(
            f"Pembelian {qty} unit berhasil disimpan"
        )

    conn.close()

elif menu == "Laporan":

    import sqlite3
    import pandas as pd

    st.header("Laporan Transaksi")

    conn = sqlite3.connect("tirta_affiyah.db")

    # =====================
    # RIWAYAT PEMBELIAN
    # =====================

    st.subheader("Riwayat Pembelian")

    pembelian_df = pd.read_sql("""
        SELECT
            pb.id,
            pb.tanggal,
            p.nama_produk,
            pb.qty
        FROM pembelian pb
        JOIN produk p
            ON pb.produk_id = p.id
        ORDER BY pb.id DESC
    """, conn)

    st.dataframe(
        pembelian_df,
        use_container_width=True
    )

    st.subheader("Hapus Pembelian")

    if len(pembelian_df) > 0:

        id_hapus_beli = st.selectbox(
            "Pilih ID Pembelian",
            pembelian_df["id"],
            key="hapus_beli"
        )

        if st.button("Hapus Data Pembelian"):

            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM pembelian WHERE id=?",
                (int(id_hapus_beli),)
            )

            conn.commit()

            st.success("Data pembelian berhasil dihapus")

            st.rerun()

    # =====================
    # RIWAYAT PENJUALAN
    # =====================

    st.subheader("Riwayat Penjualan")

    penjualan_df = pd.read_sql("""
        SELECT
            pj.id,
            pj.tanggal,
            p.nama_produk,
            pj.qty
        FROM penjualan pj
        JOIN produk p
            ON pj.produk_id = p.id
        ORDER BY pj.id DESC
    """, conn)

    st.dataframe(
        penjualan_df,
        use_container_width=True
    )

    st.subheader("Hapus Penjualan")

    if len(penjualan_df) > 0:

        id_hapus_jual = st.selectbox(
            "Pilih ID Penjualan",
            penjualan_df["id"],
            key="hapus_jual"
        )

        if st.button("Hapus Data Penjualan"):

            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM penjualan WHERE id=?",
                (int(id_hapus_jual),)
            )

            conn.commit()

            st.success("Data penjualan berhasil dihapus")

            st.rerun()

    conn.close()

elif menu == "Pembelian":
    st.header("Input Pembelian")

elif menu == "Laporan":
    st.header("Laporan")