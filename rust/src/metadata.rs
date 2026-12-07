pub type Alpha2 = [u8; 2];
pub type Alpha3 = [u8; 3];

pub fn str_to_alpha2(s: &str) -> Option<Alpha2> {
    let bytes = s.trim().as_bytes();
    if bytes.len() == 2 {
        Some([bytes[0].to_ascii_uppercase(), bytes[1].to_ascii_uppercase()])
    } else {
        None
    }
}

pub fn str_to_alpha3(s: &str) -> Option<Alpha3> {
    let bytes = s.trim().as_bytes();
    if bytes.len() == 3 {
        Some([
            bytes[0].to_ascii_uppercase(),
            bytes[1].to_ascii_uppercase(),
            bytes[2].to_ascii_uppercase(),
        ])
    } else {
        None
    }
}

pub fn alpha2_to_string(a: &Alpha2) -> String {
    std::str::from_utf8(a).unwrap_or("").to_string()
}

pub fn alpha3_to_string(a: &Alpha3) -> String {
    std::str::from_utf8(a).unwrap_or("").to_string()
}
