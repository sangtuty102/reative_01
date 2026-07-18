import 'package:flutter/material.dart';
import 'package:get/get.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// Dịch vụ quản lý Đa ngôn ngữ (i18n) cho 11 ngôn ngữ của bài tập
class LocalizationService extends GetxService {
  final SharedPreferences _prefs;
  static const String _localeKey = 'languageCode';

  LocalizationService(this._prefs);

  /// Ngôn ngữ mặc định
  static const Locale fallbackLocale = Locale('vi', 'VN');

  /// Danh sách 11 ngôn ngữ được hỗ trợ dịch
  static const Map<String, String> languages = {
    'vi': 'Tiếng Việt',
    'en': 'English',
    'es': 'Español',
    'fr': 'Français',
    'zh': '中文',
    'ko': '한국어',
    'ru': 'Русский',
    'it': 'Italiano',
    'tr': 'Türkçe',
    'hi': 'हिन्दी',
    'pl': 'Polski',
  };

  static final locales = [
    const Locale('vi', 'VN'),
    const Locale('en', 'US'),
    const Locale('es', 'ES'),
    const Locale('fr', 'FR'),
    const Locale('zh', 'CN'),
    const Locale('ko', 'KR'),
    const Locale('ru', 'RU'),
    const Locale('it', 'IT'),
    const Locale('tr', 'TR'),
    const Locale('hi', 'IN'),
    const Locale('pl', 'PL'),
  ];

  /// Biến lưu trữ mã ngôn ngữ hiện tại (Reactive)
  late final RxString currentLanguageCode;

  /// Khởi tạo dịch vụ
  Future<LocalizationService> init() async {
    currentLanguageCode = (_prefs.getString(_localeKey) ?? 'vi').obs;
    return this;
  }

  /// Lấy ngôn ngữ hiện tại đang được lưu
  Locale get currentLocale {
    final code = currentLanguageCode.value.toLowerCase();
    switch (code) {
      case 'vi': return const Locale('vi', 'VN');
      case 'es': return const Locale('es', 'ES');
      case 'fr': return const Locale('fr', 'FR');
      case 'zh': return const Locale('zh', 'CN');
      case 'ko': return const Locale('ko', 'KR');
      case 'ru': return const Locale('ru', 'RU');
      case 'it': return const Locale('it', 'IT');
      case 'tr': return const Locale('tr', 'TR');
      case 'hi': return const Locale('hi', 'IN');
      case 'pl': return const Locale('pl', 'PL');
      default: return const Locale('en', 'US');
    }
  }

  /// Đổi ngôn ngữ sang mã chỉ định
  void changeLanguage(String langCode) {
    if (!languages.containsKey(langCode)) return;
    currentLanguageCode.value = langCode;
    _prefs.setString(_localeKey, langCode);
    
    Locale targetLocale;
    switch (langCode) {
      case 'vi': targetLocale = const Locale('vi', 'VN'); break;
      case 'es': targetLocale = const Locale('es', 'ES'); break;
      case 'fr': targetLocale = const Locale('fr', 'FR'); break;
      case 'zh': targetLocale = const Locale('zh', 'CN'); break;
      case 'ko': targetLocale = const Locale('ko', 'KR'); break;
      case 'ru': targetLocale = const Locale('ru', 'RU'); break;
      case 'it': targetLocale = const Locale('it', 'IT'); break;
      case 'tr': targetLocale = const Locale('tr', 'TR'); break;
      case 'hi': targetLocale = const Locale('hi', 'IN'); break;
      case 'pl': targetLocale = const Locale('pl', 'PL'); break;
      default: targetLocale = const Locale('en', 'US');
    }
    Get.updateLocale(targetLocale);
  }
}

