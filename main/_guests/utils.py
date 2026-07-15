def generate_username() -> str:
    from wonderwords import RandomWord

    r: RandomWord = RandomWord()

    return "-".join(
        f"{r.word(word_min_length=3, word_max_length=8, include_categories=[a])}"
        for a in ["adjectives", "noun", "verb"]
    )


def generate_avatar(seed: int | str, style: str) -> str | bytes:
    from dicebear import Avatar, Style
    from importlib.resources import files

    style_input: Style = Style.from_json(
        files("dicebear_styles").joinpath(f"{style}.json").read_text("utf-8")
    )
    avatar: Avatar = Avatar(
        style_input,
        {
            "seed": str(seed),
            "borderRadius": 50,
        },
    )

    return avatar.to_string()
