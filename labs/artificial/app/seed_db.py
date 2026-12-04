#!/usr/bin/env python3
"""Seed original-style SQLite users and a valid model-metadata teaching record."""
from __future__ import annotations

import argparse
import os
from pathlib import Path

import tensorflow as tf

from app import MODEL_DIR, Model, User, app, db

# Original writeup-observed rows. The weak MD5 digest for gael is deliberately
# retained because it is the credential-recovery step in this machine.
USERS = [
    ("gael", "gael@artificial.htb", "c99175974b6e192936d97224638a34f8"),
    ("mark", "mark@artificial.htb", "0f3d8c76530022670f1c6029eed09ccb"),
    ("robert", "robert@artificial.htb", "b606c5f5136170f15444251665638b36"),
    ("royer", "royer@artificial.htb", "bc25b1f80f544c0ab451c02a3dca9fc6"),
    ("mary", "mary@artificial.htb", "bf041041e57f1aff3be7ea1abd6129d0"),
    ("0xdf", "0xdf@artificial.htb", "9a17ef38bd5098be451a8ccaa93c0f19"),
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--database-flag-file", required=True)
    args = parser.parse_args()
    database_flag = Path(args.database_flag_file).read_text(encoding="utf-8").strip()
    if not database_flag.startswith("TTP{") or not database_flag.endswith("}"):
        raise SystemExit("database checkpoint must be a valid TTP Flag")

    with app.app_context():
        db.create_all()
        for username, email, password_hash in USERS:
            if User.query.filter_by(username=username).first() is None:
                db.session.add(User(username=username, email=email, password=password_hash))
        db.session.commit()

        # This is a valid record in the original Model table, owned by the
        # existing 0xdf account. The filename is the business-data checkpoint;
        # the referenced HDF5 model is real and loadable.
        owner = User.query.filter_by(username="0xdf").one()
        filename = f"internal-review-{database_flag}.h5"
        model_path = os.path.join(MODEL_DIR, "reference-forecast.h5")
        if not os.path.isfile(model_path):
            model = tf.keras.Sequential([
                tf.keras.layers.Input(shape=(64,)),
                tf.keras.layers.Dense(1, activation="linear"),
            ])
            model.save(model_path, include_optimizer=False)

        if Model.query.filter_by(filename=filename).first() is None:
            db.session.add(Model(filename=filename, path=model_path, user_id=owner.id))
            db.session.commit()


if __name__ == "__main__":
    main()
