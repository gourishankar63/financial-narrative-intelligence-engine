pub mod aho;
pub mod builder;
pub mod entity;
pub mod entity_type;
pub mod loader;
pub mod matcher;
pub mod metadata;

pub use builder::CountryDatabaseBuilder;
pub use entity::{CountryEntry, CountryMatch};
pub use entity_type::{EntityType, MatchType};
pub use matcher::CountryLookupDatabase;

use std::ffi::{CStr, CString};
use std::os::raw::c_char;

// ─── C-ABI FFI Interface for Python ctypes ───────────────────────────────────

/// Allocates and builds the CountryLookupDatabase from the master JSON file path
#[no_mangle]
pub unsafe extern "C" fn country_lookup_new(
    json_path: *const c_char,
    entity_label: *const c_char,
) -> *mut CountryLookupDatabase {
    if json_path.is_null() {
        return std::ptr::null_mut();
    }

    let c_str = CStr::from_ptr(json_path);
    let path_str = match c_str.to_str() {
        Ok(s) => s,
        Err(_) => return std::ptr::null_mut(),
    };

    let label_str = if !entity_label.is_null() {
        CStr::from_ptr(entity_label).to_str().ok().map(|s| s.to_string())
    } else {
        None
    };

    let mut builder = CountryDatabaseBuilder::new().with_json_file(path_str);
    if let Some(lbl) = label_str {
        builder = builder.with_entity_label(lbl);
    }

    match builder.build() {
        Ok(db) => Box::into_raw(Box::new(db)),
        Err(e) => {
            eprintln!("[finbert_lookup] Error initializing database: {}", e);
            std::ptr::null_mut()
        }
    }
}

/// Finds all countries in free text and returns a JSON string
#[no_mangle]
pub unsafe extern "C" fn country_lookup_find(
    db_ptr: *mut CountryLookupDatabase,
    text_ptr: *const c_char,
) -> *mut c_char {
    if db_ptr.is_null() || text_ptr.is_null() {
        return CString::new("[]").unwrap().into_raw();
    }

    let db = &*db_ptr;
    let text = match CStr::from_ptr(text_ptr).to_str() {
        Ok(s) => s,
        Err(_) => return CString::new("[]").unwrap().into_raw(),
    };

    let matches = db.find_in_text(text);
    let json_bytes = serde_json::to_vec(&matches).unwrap_or_else(|_| b"[]".to_vec());
    let c_string = CString::new(json_bytes).unwrap_or_else(|_| CString::new("[]").unwrap());
    c_string.into_raw()
}

/// Looks up an exact country query
#[no_mangle]
pub unsafe extern "C" fn country_lookup_exact(
    db_ptr: *mut CountryLookupDatabase,
    query_ptr: *const c_char,
) -> *mut c_char {
    if db_ptr.is_null() || query_ptr.is_null() {
        return std::ptr::null_mut();
    }

    let db = &*db_ptr;
    let query = match CStr::from_ptr(query_ptr).to_str() {
        Ok(s) => s,
        Err(_) => return std::ptr::null_mut(),
    };

    match db.lookup_exact(query) {
        Some(m) => {
            let json_str = serde_json::to_string(&m).unwrap_or_else(|_| "{}".to_string());
            CString::new(json_str).unwrap_or_else(|_| CString::new("{}").unwrap()).into_raw()
        }
        None => std::ptr::null_mut(),
    }
}

/// Frees the database engine
#[no_mangle]
pub unsafe extern "C" fn country_lookup_free(db_ptr: *mut CountryLookupDatabase) {
    if !db_ptr.is_null() {
        drop(Box::from_raw(db_ptr));
    }
}

/// Frees strings returned by country_lookup_find or country_lookup_exact
#[no_mangle]
pub unsafe extern "C" fn country_lookup_free_string(str_ptr: *mut c_char) {
    if !str_ptr.is_null() {
        drop(CString::from_raw(str_ptr));
    }
}

// ─── Rust Unit Tests ─────────────────────────────────────────────────────────

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;

    fn get_test_master_path() -> PathBuf {
        let manifest_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
        manifest_dir.parent().unwrap().join("lookup/data/countries_master.json")
    }

    #[test]
    fn test_exact_country_matching() {
        let path = get_test_master_path();
        let db = CountryDatabaseBuilder::new()
            .with_json_file(path)
            .build()
            .expect("Failed to build database");

        let text = "Shipment from Hamburg, Germany to Singapore Port.";
        let matches = db.find_in_text(text);
        assert_eq!(matches.len(), 2);
        assert_eq!(matches[0].canonical_name, "Germany");
        assert_eq!(matches[0].value, "Germany");
        assert_eq!(matches[0].country_code.as_deref(), Some("DEU"));

        assert_eq!(matches[1].canonical_name, "Singapore");
        assert_eq!(matches[1].value, "Singapore");
        assert_eq!(matches[1].country_code.as_deref(), Some("SGP"));
    }

    #[test]
    fn test_word_boundary_safety_no_subword_false_positive() {
        let path = get_test_master_path();
        let db = CountryDatabaseBuilder::new()
            .with_json_file(path)
            .build()
            .expect("Failed to build database");

        // "Oman" inside "Woman" must NOT match
        let text = "The woman entered the bank branch.";
        let matches = db.find_in_text(text);
        assert!(matches.is_empty(), "Oman matched falsely inside Woman!");
    }

    #[test]
    fn test_native_and_translation_names() {
        let path = get_test_master_path();
        let db = CountryDatabaseBuilder::new()
            .with_json_file(path)
            .build()
            .expect("Failed to build database");

        let text = "Zahlung erfolgt in Deutschland nach Rechnungsstellung.";
        let matches = db.find_in_text(text);
        assert_eq!(matches.len(), 1);
        assert_eq!(matches[0].canonical_name, "Germany");
        assert_eq!(matches[0].value, "Deutschland");
    }

    #[test]
    fn test_historic_country_matching() {
        let path = get_test_master_path();
        let db = CountryDatabaseBuilder::new()
            .with_json_file(path)
            .build()
            .expect("Failed to build database");

        let text = "Historical trade contract under USSR governance.";
        let matches = db.find_in_text(text);
        assert_eq!(matches.len(), 1);
        assert!(matches[0].canonical_name.contains("USSR"));
        assert_eq!(matches[0].value, "USSR");
        assert!(matches[0].is_historic);
    }

    #[test]
    fn test_context_gated_alpha2_codes() {
        let path = get_test_master_path();
        let db = CountryDatabaseBuilder::new()
            .with_json_file(path)
            .build()
            .expect("Failed to build database");

        // 1. Bare "in" or "us" in text must NOT match
        let normal_text = "We are in the room with us.";
        let normal_matches = db.find_in_text(normal_text);
        assert!(normal_matches.is_empty(), "Bare words 'in'/'us' matched falsely!");

        // 2. Context-gated "ORIGIN: SY" must match Syria
        let context_text = "TRADE DOC: ORIGIN: SY / CARGO: CRUDE OIL";
        let context_matches = db.find_in_text(context_text);
        assert_eq!(context_matches.len(), 1);
        assert_eq!(context_matches[0].canonical_name, "Syria");
        assert_eq!(context_matches[0].value, "SY");
    }

    #[test]
    fn test_fuzzy_matching_on_typos() {
        let path = get_test_master_path();
        let db = CountryDatabaseBuilder::new()
            .with_json_file(path)
            .build()
            .expect("Failed to build database");

        let text = "Delivery to Singapre port warehouse.";
        let matches = db.find_in_text(text);
        assert_eq!(matches.len(), 1);
        assert_eq!(matches[0].canonical_name, "Singapore");
        assert_eq!(matches[0].value, "Singapre");
        assert_eq!(matches[0].match_type, MatchType::Fuzzy);
    }
}
