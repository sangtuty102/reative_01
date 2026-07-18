import 'package:flutter/material.dart';
import 'package:get/get.dart';
import '../../../core/localization/localization_service.dart';
import '../../../core/theme/app_colors.dart';
import '../../../data/models/exercise_model.dart';

class ExerciseDetailView extends StatefulWidget {
  final ExerciseModel exercise;

  const ExerciseDetailView({super.key, required this.exercise});

  @override
  State<ExerciseDetailView> createState() => _ExerciseDetailViewState();
}

class _ExerciseDetailViewState extends State<ExerciseDetailView> {
  late String _selectedLanguageCode;

  // Bản đồ tên đầy đủ các ngôn ngữ
  final Map<String, String> _languageNames = {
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

  @override
  void initState() {
    super.initState();
    // Khởi tạo ngôn ngữ hiển thị theo ngôn ngữ hiện tại của app
    final appLang = Get.find<LocalizationService>().currentLanguageCode.value;
    _selectedLanguageCode = widget.exercise.instructions.containsKey(appLang)
        ? appLang
        : (widget.exercise.instructions.containsKey('en')
            ? 'en'
            : widget.exercise.instructions.keys.first);
  }

  @override
  Widget build(BuildContext context) {
    final colors = AppColors.current;
    final isVi =
        Get.find<LocalizationService>().currentLanguageCode.value == 'vi';
    final currentLocale = Get.find<LocalizationService>().currentLocale;

    // Lấy tên bài tập theo locale hiện tại của app
    final exerciseTitle = widget.exercise.getName(currentLocale.languageCode);

    return Scaffold(
      backgroundColor: colors.bgGrey10,
      appBar: AppBar(
        title: Text(
          isVi ? 'Chi tiết bài tập' : 'Exercise Details',
          style: TextStyle(
              color: colors.textGrey90,
              fontWeight: FontWeight.bold,
              fontSize: 18),
        ),
        backgroundColor: colors.bgGrey0,
        elevation: 0,
        iconTheme: IconThemeData(color: colors.textGrey90),
      ),
      body: SingleChildScrollView(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // 1. Khung hiển thị Animation GIF
            Container(
              width: double.infinity,
              height: Get.width * 0.85,
              margin: const EdgeInsets.all(16),
              decoration: BoxDecoration(
                color: colors.bgGrey0,
                borderRadius: BorderRadius.circular(24),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withOpacity(0.02),
                    blurRadius: 15,
                    offset: const Offset(0, 8),
                  ),
                ],
                border: Border.all(color: colors.borderGrey20),
              ),
              child: ClipRRect(
                borderRadius: BorderRadius.circular(24),
                child: Stack(
                  children: [
                    // Ảnh động GIF tự chạy từ CDN
                    Center(
                      child: Image.asset(
                        widget.exercise.localGif,
                        key: ValueKey(widget.exercise.localGif),
                        gaplessPlayback: true,
                        fit: BoxFit.contain,
                        width: double.infinity,
                        height: double.infinity,
                        errorBuilder: (context, error, stackTrace) {
                          return Image.asset(
                            widget.exercise.localImage,
                            key: ValueKey(widget.exercise.localImage),
                            gaplessPlayback: true,
                            fit: BoxFit.contain,
                            width: double.infinity,
                            height: double.infinity,
                            errorBuilder: (context, error, stackTrace) {
                              return Image.asset(
                                widget.exercise.localImage,
                                key: ValueKey(
                                    '${widget.exercise.localImage}_fallback'),
                                gaplessPlayback: true,
                                fit: BoxFit.contain,
                              );
                            },
                          );
                        },
                      ),
                    ),

                    // Nút Tag biểu thị thiết bị/category ở góc ảnh
                    Positioned(
                      bottom: 12,
                      right: 12,
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 10, vertical: 4),
                        decoration: BoxDecoration(
                          color: colors.bgGrey90.withOpacity(0.85),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(
                          widget.exercise.category.toUpperCase(),
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 10,
                            fontWeight: FontWeight.w700,
                            letterSpacing: 0.5,
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),

            // Tên bài tập
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    exerciseTitle,
                    style: TextStyle(
                      color: colors.textGrey90,
                      fontSize: 22,
                      fontWeight: FontWeight.bold,
                      height: 1.25,
                    ),
                  ),
                  if (widget.exercise.nameVi != null &&
                      widget.exercise.nameVi != widget.exercise.name) ...[
                    const SizedBox(height: 4),
                    Text(
                      widget.exercise.name,
                      style: TextStyle(
                        color: colors.textGrey50,
                        fontSize: 14,
                        fontStyle: FontStyle.italic,
                      ),
                    ),
                  ],
                ],
              ),
            ),
            const SizedBox(height: 16),

            // 2. Lưới thông số (Metadata Grid)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16),
              child: GridView.count(
                crossAxisCount: 2,
                shrinkWrap: true,
                physics: const NeverScrollableScrollPhysics(),
                childAspectRatio: 2.2,
                crossAxisSpacing: 10,
                mainAxisSpacing: 10,
                children: [
                  _buildMetadataCard(
                    title: isVi ? 'Nhóm cơ chính' : 'Target Muscle',
                    value: widget.exercise.target,
                    icon: Icons.fitness_center_rounded,
                    colors: colors,
                  ),
                  _buildMetadataCard(
                    title: isVi ? 'Thiết bị' : 'Equipment',
                    value: widget.exercise.equipment,
                    icon: Icons.construction_rounded,
                    colors: colors,
                  ),
                ],
              ),
            ),

            // Các nhóm cơ hỗ trợ (Synergist muscles)
            if (widget.exercise.muscleGroup.isNotEmpty) ...[
              Padding(
                padding: const EdgeInsets.fromLTRB(20, 16, 20, 0),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      isVi ? 'Cơ phụ trợ liên quan' : 'Synergist Muscles',
                      style: TextStyle(
                        color: colors.textGrey90,
                        fontSize: 14,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 8),
                    Wrap(
                      spacing: 8,
                      runSpacing: 8,
                      children: widget.exercise.muscleGroup.map((muscle) {
                        return Container(
                          padding: const EdgeInsets.symmetric(
                              horizontal: 12, vertical: 6),
                          decoration: BoxDecoration(
                            color: colors.bgGrey0,
                            borderRadius: BorderRadius.circular(10),
                            border: Border.all(color: colors.borderGrey20),
                          ),
                          child: Text(
                            muscle,
                            style: TextStyle(
                              color: colors.textGrey70,
                              fontSize: 12,
                              fontWeight: FontWeight.w500,
                            ),
                          ),
                        );
                      }).toList(),
                    ),
                  ],
                ),
              ),
            ],

            // 3. Khối Hướng dẫn tập luyện (Instructions)
            Container(
              margin: const EdgeInsets.all(16),
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                color: colors.bgGrey0,
                borderRadius: BorderRadius.circular(20),
                border: Border.all(color: colors.borderGrey20),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        isVi ? 'Hướng dẫn các bước' : 'Instructions',
                        style: TextStyle(
                          color: colors.textGrey90,
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      Icon(Icons.menu_book_rounded,
                          color: colors.textGrey50, size: 20),
                    ],
                  ),
                  const SizedBox(height: 14),

                  // Thanh chọn Ngôn ngữ Hướng dẫn
                  SingleChildScrollView(
                    scrollDirection: Axis.horizontal,
                    child: Row(
                      children:
                          widget.exercise.instructions.keys.map((langKey) {
                        final isSelected = _selectedLanguageCode == langKey;
                        final displayName =
                            _languageNames[langKey] ?? langKey.toUpperCase();

                        return GestureDetector(
                          onTap: () {
                            setState(() {
                              _selectedLanguageCode = langKey;
                            });
                          },
                          child: Container(
                            margin: const EdgeInsets.only(right: 6),
                            padding: const EdgeInsets.symmetric(
                                horizontal: 12, vertical: 6),
                            decoration: BoxDecoration(
                              color: isSelected
                                  ? colors.bgPrimary50
                                  : colors.bgGrey10,
                              borderRadius: BorderRadius.circular(20),
                              border: Border.all(
                                color: isSelected
                                    ? Colors.transparent
                                    : colors.borderGrey30,
                              ),
                            ),
                            child: Text(
                              displayName,
                              style: TextStyle(
                                color: isSelected
                                    ? colors.bgGrey0
                                    : colors.textGrey70,
                                fontSize: 12,
                                fontWeight: isSelected
                                    ? FontWeight.bold
                                    : FontWeight.normal,
                              ),
                            ),
                          ),
                        );
                      }).toList(),
                    ),
                  ),
                  const SizedBox(height: 18),

                  // Các bước hướng dẫn chi tiết
                  _buildInstructionsList(colors),
                ],
              ),
            ),

            const SizedBox(height: 32),
          ],
        ),
      ),
    );
  }

  /// Thẻ thông tin metadata
  Widget _buildMetadataCard({
    required String title,
    required String value,
    required IconData icon,
    required AppColors colors,
  }) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
      decoration: BoxDecoration(
        color: colors.bgGrey0,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: colors.borderGrey20),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: BoxDecoration(
              color: colors.bgPrimary10,
              borderRadius: BorderRadius.circular(10),
            ),
            child: Icon(icon, color: colors.textPrimary70, size: 18),
          ),
          const SizedBox(width: 10),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(
                  title,
                  style: TextStyle(
                      color: colors.textGrey40,
                      fontSize: 10,
                      fontWeight: FontWeight.w600),
                ),
                const SizedBox(height: 2),
                Text(
                  value,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                    color: colors.textGrey80,
                    fontSize: 13,
                    fontWeight: FontWeight.bold,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  /// Danh sách các bước
  Widget _buildInstructionsList(AppColors colors) {
    final steps = widget.exercise.getInstructionSteps(_selectedLanguageCode);

    if (steps.isEmpty) {
      return Text(
        Get.find<LocalizationService>().currentLanguageCode.value == 'vi'
            ? 'Không có hướng dẫn bằng ngôn ngữ này.'
            : 'No instructions available in this language.',
        style: TextStyle(
            color: colors.textGrey50,
            fontSize: 13,
            fontStyle: FontStyle.italic),
      );
    }

    return ListView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      itemCount: steps.length,
      itemBuilder: (context, index) {
        return Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Vòng số index
              Container(
                margin: const EdgeInsets.only(top: 2),
                width: 22,
                height: 22,
                decoration: BoxDecoration(
                  color: colors.bgPrimary10,
                  shape: BoxShape.circle,
                ),
                child: Center(
                  child: Text(
                    '${index + 1}',
                    style: TextStyle(
                      color: colors.textPrimary70,
                      fontWeight: FontWeight.bold,
                      fontSize: 11,
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 12),

              // Nội dung bước
              Expanded(
                child: Text(
                  steps[index],
                  style: TextStyle(
                    color: colors.textGrey80,
                    fontSize: 14,
                    height: 1.45,
                  ),
                ),
              ),
            ],
          ),
        );
      },
    );
  }
}
