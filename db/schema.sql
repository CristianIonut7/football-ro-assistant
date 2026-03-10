CREATE TABLE meciuri (
    id_meci INTEGER PRIMARY KEY,
    etapa INTEGER,
    data DATE,
    echipa_gazda VARCHAR(100),
    echipa_oaspeti VARCHAR(100),
    goluri_gazda INTEGER,
    goluri_oaspeti INTEGER,
    faza VARCHAR(50)
);

CREATE TABLE evenimente (
    id SERIAL PRIMARY KEY,
    id_meci INTEGER REFERENCES meciuri(id_meci),
    tip VARCHAR(30),
    echipa VARCHAR(10),
    minut INTEGER,
    jucator VARCHAR(100),
    jucator_in VARCHAR(100)
);

CREATE TABLE avancronici (
    id_meci INTEGER PRIMARY KEY REFERENCES meciuri(id_meci),
    text TEXT
);