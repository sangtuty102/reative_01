class ExerciseModel {
  final String id;
  final String name;
  final String? nameVi;
  final String category;
  final String target;
  final List<String> muscleGroup;
  final String equipment;
  final Map<String, String> instructions;
  final String gifPath;
  final String imagePath;

  ExerciseModel({
    required this.id,
    required this.name,
    this.nameVi,
    required this.category,
    required this.target,
    required this.muscleGroup,
    required this.equipment,
    required this.instructions,
    required this.gifPath,
    required this.imagePath,
  });

  /// Get the local asset path for the image thumbnail
  String get localImage => 'assets/$imagePath';

  /// Get the local asset path for the animation GIF
  String get localGif => 'assets/$gifPath';

  factory ExerciseModel.fromJson(Map<String, dynamic> json) {
    // Parse instructions map safely
    final instJson = json['instructions'] as Map<String, dynamic>? ?? {};
    final Map<String, String> parsedInstructions = {};
    instJson.forEach((key, value) {
      if (value is String) {
        parsedInstructions[key] = value;
      } else if (value is List) {
        // Fallback in case some translation is formatted as list
        parsedInstructions[key] = value.join(' ');
      } else {
        parsedInstructions[key] = value?.toString() ?? '';
      }
    });

    // Parse muscleGroup list safely
    final muscleJson = json['muscleGroup'];
    List<String> parsedMuscles = [];
    if (muscleJson is List) {
      parsedMuscles = muscleJson.map((e) => e.toString()).toList();
    } else if (muscleJson is String) {
      parsedMuscles = [muscleJson];
    }

    final id = json['id']?.toString() ?? '';

    final gifPath = json['gif_url']?.toString() ?? '';
    final imagePath = json['image']?.toString() ?? '';

    return ExerciseModel(
      id: id,
      name: json['name']?.toString() ?? '',
      nameVi: json['name_vi']?.toString(),
      category: json['category']?.toString() ?? '',
      target: json['target']?.toString() ?? '',
      muscleGroup: parsedMuscles,
      equipment: json['equipment']?.toString() ?? '',
      instructions: parsedInstructions,
      gifPath: gifPath,
      imagePath: imagePath,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'name_vi': nameVi,
      'category': category,
      'target': target,
      'muscleGroup': muscleGroup,
      'equipment': equipment,
      'instructions': instructions,
      'gif_url': gifPath,
      'image': imagePath,
    };
  }

  /// Get name based on current language
  String getName(String locale) {
    if (locale.toLowerCase().startsWith('vi')) {
      return nameVi ?? name;
    }
    return name;
  }

  /// Get instructions text for a language, fallback to English
  String getInstructionsText(String locale) {
    final lang = locale.split('_').first.toLowerCase();
    if (instructions.containsKey(lang) && instructions[lang]!.isNotEmpty) {
      return instructions[lang]!;
    }
    return instructions['en'] ?? '';
  }

  /// Get instructions as step-by-step list of sentences
  List<String> getInstructionSteps(String locale) {
    final text = getInstructionsText(locale);
    if (text.isEmpty) return [];
    
    // Split sentences by dot followed by space or end of string, avoiding splitting abbreviations if any.
    // Standard split by period.
    return text
        .split(RegExp(r'\.(?=\s|$)'))
        .map((e) => e.trim())
        .where((e) => e.isNotEmpty)
        .toList();
  }
}
