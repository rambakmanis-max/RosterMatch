import streamlit as st
import pandas as pd
import re
from io import BytesIO
import pdfplumber


# ============================================================
# CONFIG
# ============================================================

st.set_page_config(
    page_title="RosterMatch",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ============================================================
# STYLE
# ============================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #F7F8FC;
}

.block-container {
    max-width: 1180px;
    padding-top: 30px;
    padding-bottom: 60px;
}


/* =========================================================
   HEADER
========================================================= */

.header {
    background: #FFFFFF;
    border: 1px solid #E8EAF1;
    border-radius: 20px;
    padding: 25px 28px;
    margin-bottom: 22px;
}

.logo {
    font-size: 29px;
    font-weight: 800;
    letter-spacing: -1px;
    color: #202636;
}

.logo span {
    color: #6C63FF;
}

.tagline {
    color: #7A8191;
    font-size: 13px;
    margin-top: 5px;
}


/* =========================================================
   CARD
========================================================= */

.card {
    background: #FFFFFF;
    border: 1px solid #E8EAF1;
    border-radius: 18px;
    padding: 22px;
    margin-bottom: 18px;
}

.card-title {
    color: #202636;
    font-size: 19px;
    font-weight: 700;
    margin-bottom: 5px;
}

.card-desc {
    color: #7A8191;
    font-size: 13px;
}


/* =========================================================
   INFO
========================================================= */

.info-box {
    background: #F1F3FF;
    border-radius: 14px;
    padding: 15px 17px;
    color: #555D72;
    font-size: 13px;
    line-height: 1.8;
    margin-bottom: 18px;
}


/* =========================================================
   STEP
========================================================= */

.step-card {
    background: #FFFFFF;
    border: 1px solid #E8EAF1;
    border-radius: 14px;
    padding: 14px;
    text-align: center;
}

.step-number {
    font-size: 11px;
    color: #6C63FF;
    font-weight: 800;
}

.step-name {
    font-size: 14px;
    font-weight: 700;
    color: #303747;
    margin-top: 4px;
}


/* =========================================================
   STAT
========================================================= */

.stat-card {
    background: #FFFFFF;
    border: 1px solid #E8EAF1;
    border-radius: 16px;
    padding: 18px;
}

.stat-label {
    color: #7A8191;
    font-size: 12px;
}

.stat-value {
    color: #202636;
    font-size: 27px;
    font-weight: 800;
    margin-top: 5px;
}


/* =========================================================
   SUCCESS
========================================================= */

.success-box {
    background: #ECF9F1;
    border: 1px solid #D5F0DF;
    border-radius: 13px;
    padding: 14px 16px;
    color: #237A47;
    font-size: 13px;
}


/* =========================================================
   WARNING
========================================================= */

.warning-box {
    background: #FFF7E8;
    border: 1px solid #F4E2B7;
    border-radius: 13px;
    padding: 14px 16px;
    color: #8A6518;
    font-size: 13px;
}


/* =========================================================
   BUTTON
========================================================= */

.stButton > button {
    min-height: 44px;
    border-radius: 10px;
    font-weight: 600;
}


/* =========================================================
   FILE UPLOADER
========================================================= */

[data-testid="stFileUploader"] {
    background: #FFFFFF;
    border-radius: 14px;
}


/* =========================================================
   DATA EDITOR
========================================================= */

[data-testid="stDataEditor"] {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================

if "roster_data" not in st.session_state:
    st.session_state.roster_data = None

if "file_name" not in st.session_state:
    st.session_state.file_name = ""


# ============================================================
# EMAIL REGEX
# ============================================================

EMAIL_REGEX = re.compile(
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
)


# ============================================================
# TEXT CLEANER
# ============================================================

def clean_text(value):

    if value is None:
        return ""

    try:
        if pd.isna(value):
            return ""
    except:
        pass

    text = str(value)

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# EMAIL CLEANER
# ============================================================

def clean_email(value):

    if not value:
        return ""

    email = str(value).strip().lower()

    email = email.replace(
        " ",
        ""
    )

    email = email.strip(
        ".,;:|()[]{}<>"
    )

    return email


# ============================================================
# EXTRACT EMAIL
# ============================================================

def extract_emails(text):

    if not text:
        return []

    emails = EMAIL_REGEX.findall(
        str(text)
    )

    cleaned = []

    for email in emails:

        email = clean_email(
            email
        )

        if email not in cleaned:

            cleaned.append(
                email
            )

    return cleaned


# ============================================================
# CORPORATE EMAIL
# ============================================================

def is_corporate(email):

    email = clean_email(
        email
    )

    return (
        email.endswith("@sevima.id")
        or
        email.endswith("@sevima.com")
    )


def get_corporate_email(text):

    emails = extract_emails(
        text
    )

    for email in emails:

        if is_corporate(email):

            return email

    return ""


# ============================================================
# CLEAN NAME
# ============================================================

def clean_name(name):

    if not name:
        return ""

    name = str(name)

    # Hapus email
    name = EMAIL_REGEX.sub(
        "",
        name
    )

    # Hapus nomor di awal
    #
    # 1 Budi Santoso
    # 01. Budi Santoso
    # 001) Budi Santoso

    name = re.sub(
        r"^\s*\d+\s*[\.\-\)]?\s*",
        "",
        name
    )

    # Hapus karakter tabel
    name = name.replace(
        "|",
        " "
    )

    name = name.replace(
        "•",
        " "
    )

    name = name.replace(
        "–",
        " "
    )

    name = name.replace(
        "—",
        " "
    )

    name = re.sub(
        r"\s+",
        " ",
        name
    )

    name = name.strip(
        " -:;,.|"
    )

    return name.strip()


# ============================================================
# FIND NAME COLUMN
#
# UTAMA:
# name
#
# FALLBACK:
# Nama
# Nama Lengkap
# Name
# Full Name
# Peserta
# Participant
# ============================================================

def find_name_column(df):

    # Prioritas pertama: lowercase "name"
    for column in df.columns:

        if clean_text(
            column
        ).strip().lower() == "name":

            return column

    # Prioritas kedua: lowercase "nama"
    for column in df.columns:

        if clean_text(
            column
        ).strip().lower() == "nama":

            return column

    # Fallback
    possible = [
        "nama lengkap",
        "full name",
        "peserta",
        "participant",
        "participant name"
    ]

    for column in df.columns:

        normalized = (
            clean_text(column)
            .lower()
        )

        if normalized in possible:

            return column

    # Fuzzy
    for column in df.columns:

        normalized = (
            clean_text(column)
            .lower()
        )

        if (
            "nama" in normalized
            or
            "name" in normalized
            or
            "peserta" in normalized
            or
            "participant" in normalized
        ):

            return column

    return None


# ============================================================
# FIND EMAIL COLUMN
#
# UTAMA:
# email
#
# FALLBACK:
# Email
# E-mail
# Email Address
# ============================================================

def find_email_column(df):

    # Prioritas utama: lowercase "email"
    for column in df.columns:

        if clean_text(
            column
        ).strip().lower() == "email":

            return column

    possible = [
        "e-mail",
        "email address",
        "email peserta",
        "alamat email",
        "mail"
    ]

    for column in df.columns:

        normalized = (
            clean_text(column)
            .lower()
        )

        if normalized in possible:

            return column

    # Fuzzy
    for column in df.columns:

        normalized = (
            clean_text(column)
            .lower()
        )

        if "email" in normalized:

            return column

    return None


# ============================================================
# READ EXCEL
# ============================================================

def read_excel(uploaded_file):

    frames = []

    try:

        excel = pd.ExcelFile(
            uploaded_file
        )

        for sheet in excel.sheet_names:

            df = pd.read_excel(
                uploaded_file,
                sheet_name=sheet
            )

            if not df.empty:

                frames.append(
                    df
                )

    except Exception as e:

        st.error(
            f"Excel tidak dapat dibaca: {e}"
        )

        return pd.DataFrame()

    if not frames:

        return pd.DataFrame()

    return pd.concat(
        frames,
        ignore_index=True
    )


# ============================================================
# PROCESS EXCEL
# ============================================================

def process_excel(df):

    if df.empty:

        return pd.DataFrame(
            columns=[
                "name",
                "email"
            ]
        )

    name_col = find_name_column(
        df
    )

    email_col = find_email_column(
        df
    )

    results = []

    for _, row in df.iterrows():

        # --------------------------------------------
        # NAME
        # --------------------------------------------

        name = ""

        if name_col is not None:

            name = clean_name(
                row.get(
                    name_col,
                    ""
                )
            )

        # --------------------------------------------
        # EMAIL
        # --------------------------------------------

        corporate_email = ""

        # Prioritaskan kolom email
        if email_col is not None:

            corporate_email = (
                get_corporate_email(
                    row.get(
                        email_col,
                        ""
                    )
                )
            )

        # --------------------------------------------
        # Kalau kolom email tidak berhasil,
        # cari di seluruh row
        # --------------------------------------------

        if not corporate_email:

            for column in df.columns:

                value = row.get(
                    column,
                    ""
                )

                candidate = (
                    get_corporate_email(
                        value
                    )
                )

                if candidate:

                    corporate_email = (
                        candidate
                    )

                    break

        # --------------------------------------------
        # Simpan
        # --------------------------------------------

        if corporate_email:

            results.append({

                "name": name,

                "email": corporate_email

            })

    if not results:

        return pd.DataFrame(
            columns=[
                "name",
                "email"
            ]
        )

    return pd.DataFrame(
        results
    )


# ============================================================
# READ PDF TABLES
# ============================================================

def read_pdf_tables(uploaded_file):

    tables = []

    try:

        uploaded_file.seek(0)

        with pdfplumber.open(
            uploaded_file
        ) as pdf:

            for page_number, page in enumerate(
                pdf.pages,
                start=1
            ):

                extracted_tables = (
                    page.extract_tables()
                )

                for table in extracted_tables:

                    if not table:
                        continue

                    if len(table) < 2:
                        continue

                    header = table[0]

                    if not header:
                        continue

                    header = [
                        clean_text(x)
                        for x in header
                    ]

                    rows = []

                    for row in table[1:]:

                        if not row:
                            continue

                        row = list(row)

                        while len(row) < len(header):

                            row.append("")

                        row = row[
                            :len(header)
                        ]

                        rows.append(
                            [
                                clean_text(x)
                                for x in row
                            ]
                        )

                    if rows:

                        temp = pd.DataFrame(
                            rows,
                            columns=header
                        )

                        temp[
                            "__page__"
                        ] = page_number

                        tables.append(
                            temp
                        )

    except Exception:
        pass

    if not tables:

        return pd.DataFrame()

    return pd.concat(
        tables,
        ignore_index=True
    )


# ============================================================
# PROCESS PDF TABLE
# ============================================================

def process_pdf_table(df):

    if df.empty:

        return pd.DataFrame(
            columns=[
                "name",
                "email"
            ]
        )

    name_col = find_name_column(
        df
    )

    email_col = find_email_column(
        df
    )

    results = []

    for _, row in df.iterrows():

        name = ""

        if name_col is not None:

            name = clean_name(
                row.get(
                    name_col,
                    ""
                )
            )

        corporate_email = ""

        # --------------------------------------------
        # Prioritas kolom email
        # --------------------------------------------

        if email_col is not None:

            corporate_email = (
                get_corporate_email(
                    row.get(
                        email_col,
                        ""
                    )
                )
            )

        # --------------------------------------------
        # Fallback seluruh row
        # --------------------------------------------

        if not corporate_email:

            for column in df.columns:

                value = row.get(
                    column,
                    ""
                )

                candidate = (
                    get_corporate_email(
                        value
                    )
                )

                if candidate:

                    corporate_email = candidate

                    break

        if corporate_email:

            results.append({

                "name": name,

                "email": corporate_email

            })

    return pd.DataFrame(
        results,
        columns=[
            "name",
            "email"
        ]
    )


# ============================================================
# READ PDF TEXT
# ============================================================

def read_pdf_lines(uploaded_file):

    lines = []

    try:

        uploaded_file.seek(0)

        with pdfplumber.open(
            uploaded_file
        ) as pdf:

            for page_number, page in enumerate(
                pdf.pages,
                start=1
            ):

                text = page.extract_text()

                if not text:
                    continue

                for line in text.splitlines():

                    line = clean_text(
                        line
                    )

                    if line:

                        lines.append({

                            "page":
                                page_number,

                            "text":
                                line

                        })

    except Exception:
        pass

    return lines


# ============================================================
# PARSE PDF TEXT
# ============================================================

def process_pdf_text(lines):

    results = []

    for index, item in enumerate(
        lines
    ):

        line = item["text"]

        # ----------------------------------------------------
        # Cari corporate email
        # ----------------------------------------------------

        corporate_email = (
            get_corporate_email(
                line
            )
        )

        if not corporate_email:

            continue

        # ----------------------------------------------------
        # Ambil bagian sebelum email
        # ----------------------------------------------------

        before_email = line.split(
            corporate_email,
            1
        )[0]

        before_email = clean_name(
            before_email
        )

        # ----------------------------------------------------
        # Kalau bagian sebelum email
        # terlalu sedikit,
        # coba baris sebelumnya
        # ----------------------------------------------------

        name = before_email

        if (
            not name
            or
            len(name) <= 1
        ):

            if index > 0:

                previous = clean_name(
                    lines[
                        index - 1
                    ]["text"]
                )

                previous_emails = (
                    extract_emails(
                        previous
                    )
                )

                if not previous_emails:

                    name = previous

        # ----------------------------------------------------
        # Kalau masih kosong,
        # coba baris berikutnya
        # ----------------------------------------------------

        if (
            not name
            or
            len(name) <= 1
        ):

            if index + 1 < len(lines):

                next_line = clean_name(
                    lines[
                        index + 1
                    ]["text"]
                )

                next_emails = (
                    extract_emails(
                        next_line
                    )
                )

                if not next_emails:

                    name = next_line

        # ----------------------------------------------------
        # Bersihkan nomor
        # ----------------------------------------------------

        name = clean_name(
            name
        )

        # ----------------------------------------------------
        # Simpan
        # ----------------------------------------------------

        results.append({

            "name": name,

            "email": corporate_email

        })

    if not results:

        return pd.DataFrame(
            columns=[
                "name",
                "email"
            ]
        )

    return pd.DataFrame(
        results
    )


# ============================================================
# REMOVE DUPLICATES
# ============================================================

def remove_duplicates(df):

    if df.empty:

        return pd.DataFrame(
            columns=[
                "name",
                "email"
            ]
        )

    df = df.copy()

    df["name"] = (
        df["name"]
        .fillna("")
        .astype(str)
        .apply(clean_name)
    )

    df["email"] = (
        df["email"]
        .fillna("")
        .astype(str)
        .apply(clean_email)
    )

    # --------------------------------------------------------
    # Hanya corporate
    # --------------------------------------------------------

    df = df[
        df["email"].apply(
            is_corporate
        )
    ]

    # --------------------------------------------------------
    # Duplicate email
    # --------------------------------------------------------

    df = df.drop_duplicates(
        subset=["email"],
        keep="first"
    )

    # --------------------------------------------------------
    # Rapikan index
    # --------------------------------------------------------

    df = df.reset_index(
        drop=True
    )

    return df[
        [
            "name",
            "email"
        ]
    ]


# ============================================================
# MASTER FILE READER
# ============================================================

def read_file(uploaded_file):

    filename = (
        uploaded_file.name
        .lower()
    )

    # ========================================================
    # EXCEL
    # ========================================================

    if filename.endswith(
        (".xlsx", ".xls")
    ):

        raw = read_excel(
            uploaded_file
        )

        result = process_excel(
            raw
        )

        result = remove_duplicates(
            result
        )

        return result, "Excel"


    # ========================================================
    # PDF
    # ========================================================

    if filename.endswith(".pdf"):

        # ----------------------------------------------------
        # Coba PDF TABLE
        # ----------------------------------------------------

        table = read_pdf_tables(
            uploaded_file
        )

        if not table.empty:

            result = process_pdf_table(
                table
            )

            result = remove_duplicates(
                result
            )

            if not result.empty:

                return result, "PDF"


        # ----------------------------------------------------
        # Coba PDF TEXT
        # ----------------------------------------------------

        lines = read_pdf_lines(
            uploaded_file
        )

        if lines:

            result = process_pdf_text(
                lines
            )

            result = remove_duplicates(
                result
            )

            if not result.empty:

                return result, "PDF"


        return pd.DataFrame(), "PDF"


    return pd.DataFrame(), "Unknown"


# ============================================================
# GENERATE EXCEL
# ============================================================

def generate_excel(df):

    output = BytesIO()

    final_df = df[
        [
            "name",
            "email"
        ]
    ].copy()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:

        final_df.to_excel(
            writer,
            index=False,
            sheet_name="Roster"
        )

        worksheet = (
            writer.sheets["Roster"]
        )

        # Lebar kolom
        worksheet.column_dimensions[
            "A"
        ].width = 30

        worksheet.column_dimensions[
            "B"
        ].width = 40

    output.seek(0)

    return output


# ============================================================
# HEADER
# ============================================================

st.markdown("""
<div class="header">

<div class="logo">
Roster<span>Match</span>
</div>

<div class="tagline">
Automatic participant roster generator
</div>

</div>
""", unsafe_allow_html=True)


# ============================================================
# INTRO
# ============================================================

st.markdown("""
<div class="card">

<div class="card-title">
Buat Daftar Peserta Otomatis
</div>

<div class="card-desc">
Upload template peserta dalam bentuk Excel atau PDF.
RosterMatch akan mengambil nama dan email corporate secara otomatis.
</div>

</div>
""", unsafe_allow_html=True)


# ============================================================
# FLOW
# ============================================================

c1, c2, c3, c4 = st.columns(4)

with c1:

    st.markdown("""
    <div class="step-card">
        <div class="step-number">STEP 1</div>
        <div class="step-name">Upload</div>
    </div>
    """, unsafe_allow_html=True)

with c2:

    st.markdown("""
    <div class="step-card">
        <div class="step-number">STEP 2</div>
        <div class="step-name">Baca Data</div>
    </div>
    """, unsafe_allow_html=True)

with c3:

    st.markdown("""
    <div class="step-card">
        <div class="step-number">STEP 3</div>
        <div class="step-name">Edit</div>
    </div>
    """, unsafe_allow_html=True)

with c4:

    st.markdown("""
    <div class="step-card">
        <div class="step-number">STEP 4</div>
        <div class="step-name">Generate</div>
    </div>
    """, unsafe_allow_html=True)


st.markdown("###")


# ============================================================
# TEMPLATE INFO
# ============================================================

st.markdown("""
<div class="info-box">

<b>Template utama:</b><br>

<code>name</code> &nbsp;&nbsp;&nbsp; <code>email</code>

<br><br>

<b>Email corporate yang digunakan:</b><br>

✓ @sevima.id<br>
✓ @sevima.com<br><br>

Email seperti <b>@gmail.com</b> dan email personal lainnya
akan otomatis diabaikan.

</div>
""", unsafe_allow_html=True)


# ============================================================
# UPLOAD
# ============================================================

uploaded_file = st.file_uploader(
    "Upload template peserta",
    type=[
        "xlsx",
        "xls",
        "pdf"
    ],
    help="Gunakan template dengan kolom name dan email."
)


# ============================================================
# PROCESS
# ============================================================

if uploaded_file:

    with st.spinner(
        "RosterMatch sedang membaca data..."
    ):

        result, source_type = read_file(
            uploaded_file
        )

    # ========================================================
    # DATA TIDAK DITEMUKAN
    # ========================================================

    if result.empty:

        st.markdown("""
        <div class="warning-box">

        ⚠️ Data peserta belum berhasil ditemukan.

        <br><br>

        Pastikan file memiliki:
        <br>
        <b>name</b> dan <b>email</b>

        serta email corporate:
        <br>
        <b>@sevima.id</b> atau <b>@sevima.com</b>.

        </div>
        """, unsafe_allow_html=True)


    # ========================================================
    # DATA DITEMUKAN
    # ========================================================

    else:

        st.session_state.roster_data = (
            result
        )

        st.session_state.file_name = (
            uploaded_file.name
        )

        # ====================================================
        # STATS
        # ====================================================

        total = len(
            result
        )

        unique_emails = (
            result["email"].nunique()
        )

        c1, c2, c3 = st.columns(3)

        with c1:

            st.markdown(
                f"""
                <div class="stat-card">

                <div class="stat-label">
                Peserta ditemukan
                </div>

                <div class="stat-value">
                {total}
                </div>

                </div>
                """,
                unsafe_allow_html=True
            )

        with c2:

            st.markdown(
                f"""
                <div class="stat-card">

                <div class="stat-label">
                Email corporate
                </div>

                <div class="stat-value">
                {unique_emails}
                </div>

                </div>
                """,
                unsafe_allow_html=True
            )

        with c3:

            st.markdown(
                f"""
                <div class="stat-card">

                <div class="stat-label">
                File
                </div>

                <div class="stat-value"
                     style="font-size:17px;">
                {source_type}
                </div>

                </div>
                """,
                unsafe_allow_html=True
            )


        # ====================================================
        # EDIT DATA
        # ====================================================

        st.markdown("###")

        st.markdown("""
        <div class="card">

        <div class="card-title">
        ✏️ Periksa Data
        </div>

        <div class="card-desc">
        Cek dan edit nama atau email jika ada data yang perlu diperbaiki.
        </div>

        </div>
        """, unsafe_allow_html=True)


        edited_data = st.data_editor(

            st.session_state.roster_data,

            use_container_width=True,

            hide_index=True,

            num_rows="dynamic",

            column_config={

                "name":
                    st.column_config.TextColumn(
                        "name",
                        required=True
                    ),

                "email":
                    st.column_config.TextColumn(
                        "email",
                        required=True
                    )

            },

            key="roster_editor"

        )


        st.session_state.roster_data = (
            edited_data
        )


        # ====================================================
        # PREVIEW
        # ====================================================

        st.markdown("###")

        st.markdown("""
        <div class="card">

        <div class="card-title">
        👀 Preview
        </div>

        <div class="card-desc">
        Hasil generate akan menggunakan format yang sama:
        <b>name</b> dan <b>email</b>.
        </div>

        </div>
        """, unsafe_allow_html=True)


        st.dataframe(

            st.session_state.roster_data[
                [
                    "name",
                    "email"
                ]
            ],

            use_container_width=True,

            hide_index=True

        )


        # ====================================================
        # GENERATE
        # ====================================================

        st.markdown("###")

        if st.button(
            "🚀 Generate Daftar Peserta",
            type="primary",
            use_container_width=True
        ):

            final_data = (
                st.session_state.roster_data[
                    [
                        "name",
                        "email"
                    ]
                ]
                .copy()
            )

            # -----------------------------------------------
            # Bersihkan
            # -----------------------------------------------

            final_data["name"] = (
                final_data["name"]
                .fillna("")
                .astype(str)
                .apply(clean_name)
            )

            final_data["email"] = (
                final_data["email"]
                .fillna("")
                .astype(str)
                .apply(clean_email)
            )

            # -----------------------------------------------
            # Hanya corporate
            # -----------------------------------------------

            final_data = final_data[
                final_data["email"].apply(
                    is_corporate
                )
            ]

            # -----------------------------------------------
            # Generate
            # -----------------------------------------------

            excel_file = generate_excel(
                final_data
            )


            st.markdown("""
            <div class="success-box">

            ✓ Daftar peserta berhasil dibuat!

            </div>
            """, unsafe_allow_html=True)


            st.markdown("###")


            st.download_button(

                label="⬇️ Download Excel",

                data=excel_file,

                file_name=(
                    "RosterMatch.xlsx"
                ),

                mime=(
                    "application/vnd.openxmlformats-officedocument"
                    ".spreadsheetml.sheet"
                ),

                use_container_width=True

            )