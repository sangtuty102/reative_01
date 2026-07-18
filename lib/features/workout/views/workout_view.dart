import 'package:flutter/material.dart';
import 'package:get/get.dart';
import '../../../core/localization/localization_service.dart';
import '../../../core/theme/app_colors.dart';
import '../controllers/workout_controller.dart';
import 'exercise_detail_view.dart';
import '../../../data/models/exercise_model.dart';
import '../../../routes/app_routes.dart';

class WorkoutView extends StatefulWidget {
  const WorkoutView({super.key});

  @override
  State<WorkoutView> createState() => _WorkoutViewState();
}

class _WorkoutViewState extends State<WorkoutView> {
  final WorkoutController controller = Get.find<WorkoutController>();
  final ScrollController _scrollController = ScrollController();
  final TextEditingController _searchController = TextEditingController();

  @override
  void initState() {
    super.initState();
    _scrollController.addListener(_onScroll);

    // Đồng bộ ô tìm kiếm khi controller searchQuery thay đổi (vd khi reset)
    ever(controller.searchQuery, (val) {
      if (_searchController.text != val) {
        _searchController.text = val;
      }
    });
  }

  @override
  void dispose() {
    _scrollController.dispose();
    _searchController.dispose();
    super.dispose();
  }

  void _onScroll() {
    if (_scrollController.position.pixels >=
        _scrollController.position.maxScrollExtent - 200) {
      controller.loadMoreExercises();
    }
  }

  @override
  Widget build(BuildContext context) {
    final colors = AppColors.current;
    final isVi =
        Get.find<LocalizationService>().currentLanguageCode.value == 'vi';

    return Scaffold(
      backgroundColor: colors.bgGrey10,
      appBar: AppBar(
        title: Text(
          isVi ? 'Thư viện bài tập' : 'Workout Catalog',
          style: TextStyle(
            color: colors.textGrey90,
            fontWeight: FontWeight.bold,
            fontSize: 20,
          ),
        ),
        backgroundColor: colors.bgGrey0,
        elevation: 0,
        iconTheme: IconThemeData(color: colors.textGrey90),
        actions: [
          Obx(() {
            final hasActiveFilters = controller.searchQuery.isNotEmpty ||
                controller.selectedCategory.isNotEmpty ||
                controller.selectedTarget.isNotEmpty ||
                controller.selectedEquipment.isNotEmpty;

            if (!hasActiveFilters) return const SizedBox.shrink();

            return TextButton.icon(
              onPressed: () {
                controller.resetFilters();
                _searchController.clear();
              },
              icon: Icon(Icons.refresh, size: 16, color: colors.textPrimary50),
              label: Text(
                isVi ? 'Đặt lại' : 'Reset',
                style: TextStyle(color: colors.textPrimary50, fontSize: 13),
              ),
            );
          }),
        ],
      ),
      body: Column(
        children: [
          // Khối Tìm kiếm & Bộ lọc
          Container(
            padding: const EdgeInsets.fromLTRB(16, 8, 16, 16),
            decoration: BoxDecoration(
              color: colors.bgGrey0,
              borderRadius: const BorderRadius.only(
                bottomLeft: Radius.circular(20),
                bottomRight: Radius.circular(20),
              ),
              boxShadow: [
                BoxShadow(
                  color: Colors.black.withOpacity(0.03),
                  blurRadius: 10,
                  offset: const Offset(0, 5),
                ),
              ],
            ),
            child: Column(
              children: [
                // Thanh Tìm kiếm (Search Bar)
                TextField(
                  controller: _searchController,
                  onChanged: (val) => controller.searchQuery.value = val,
                  style: TextStyle(color: colors.textGrey90),
                  decoration: InputDecoration(
                    hintText:
                        isVi ? 'Tìm kiếm bài tập...' : 'Search exercises...',
                    hintStyle: TextStyle(color: colors.textGrey40),
                    prefixIcon: Icon(Icons.search, color: colors.textGrey40),
                    suffixIcon: _searchController.text.isNotEmpty
                        ? IconButton(
                            icon: Icon(Icons.clear, color: colors.textGrey40),
                            onPressed: () {
                              _searchController.clear();
                              controller.searchQuery.value = '';
                            },
                          )
                        : null,
                    filled: true,
                    fillColor: colors.bgGrey10,
                    contentPadding:
                        const EdgeInsets.symmetric(vertical: 0, horizontal: 16),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                      borderSide: BorderSide.none,
                    ),
                  ),
                ),
                const SizedBox(height: 12),

                // Nút mở Bottom Sheet các Bộ lọc
                SingleChildScrollView(
                  scrollDirection: Axis.horizontal,
                  child: Row(
                    children: [
                      _buildFilterPill(
                        label: isVi ? 'Phân loại' : 'Category',
                        value: controller.selectedCategory,
                        options: controller.categories,
                        icon: Icons.grid_view_rounded,
                        isVi: isVi,
                      ),
                      const SizedBox(width: 8),
                      _buildFilterPill(
                        label: isVi ? 'Cơ mục tiêu' : 'Target Muscle',
                        value: controller.selectedTarget,
                        options: controller.targets,
                        icon: Icons.fitness_center_rounded,
                        isVi: isVi,
                      ),
                      const SizedBox(width: 8),
                      _buildFilterPill(
                        label: isVi ? 'Thiết bị' : 'Equipment',
                        value: controller.selectedEquipment,
                        options: controller.equipments,
                        icon: Icons.construction_rounded,
                        isVi: isVi,
                      ),
                    ],
                  ),
                ),

                // Hiển thị các Chip bộ lọc đang kích hoạt
                Obx(() {
                  final activeFilters = <Widget>[];

                  if (controller.selectedCategory.isNotEmpty) {
                    activeFilters.add(_buildActiveFilterChip(
                      controller.selectedCategory.value,
                      () => controller.selectedCategory.value = '',
                    ));
                  }
                  if (controller.selectedTarget.isNotEmpty) {
                    activeFilters.add(_buildActiveFilterChip(
                      controller.selectedTarget.value,
                      () => controller.selectedTarget.value = '',
                    ));
                  }
                  if (controller.selectedEquipment.isNotEmpty) {
                    activeFilters.add(_buildActiveFilterChip(
                      controller.selectedEquipment.value,
                      () => controller.selectedEquipment.value = '',
                    ));
                  }

                  if (activeFilters.isEmpty) return const SizedBox.shrink();

                  return Padding(
                    padding: const EdgeInsets.only(top: 10),
                    child: Align(
                      alignment: Alignment.centerLeft,
                      child: Wrap(
                        spacing: 6,
                        runSpacing: 6,
                        children: activeFilters,
                      ),
                    ),
                  );
                }),
              ],
            ),
          ),

          // Danh sách bài tập
          Expanded(
            child: Obx(() {
              if (controller.isLoadingData.value) {
                return Center(
                  child: CircularProgressIndicator(
                    valueColor:
                        AlwaysStoppedAnimation<Color>(colors.bgPrimary50),
                  ),
                );
              }

              if (controller.displayedExercises.isEmpty) {
                return Center(
                  child: Column(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(Icons.fitness_center_rounded,
                          size: 64, color: colors.textGrey30),
                      const SizedBox(height: 16),
                      Text(
                        isVi
                            ? 'Không tìm thấy bài tập nào'
                            : 'No exercises found',
                        style: TextStyle(
                          color: colors.textGrey60,
                          fontSize: 16,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      const SizedBox(height: 8),
                      Text(
                        isVi
                            ? 'Hãy thử thay đổi từ khóa hoặc bộ lọc'
                            : 'Try modifying search or filters',
                        style:
                            TextStyle(color: colors.textGrey40, fontSize: 13),
                      ),
                    ],
                  ),
                );
              }

              return ListView.builder(
                controller: _scrollController,
                padding:
                    const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                itemCount: controller.displayedExercises.length + 1,
                itemBuilder: (context, index) {
                  if (index == controller.displayedExercises.length) {
                    return Obx(() {
                      if (controller.hasMore.value) {
                        return Padding(
                          padding: const EdgeInsets.symmetric(vertical: 16),
                          child: Center(
                            child: SizedBox(
                              width: 24,
                              height: 24,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                valueColor: AlwaysStoppedAnimation<Color>(
                                    colors.bgPrimary50),
                              ),
                            ),
                          ),
                        );
                      }
                      return Padding(
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        child: Center(
                          child: Text(
                            isVi
                                ? 'Đã hiển thị toàn bộ bài tập'
                                : 'Showing all exercises',
                            style: TextStyle(
                                color: colors.textGrey40, fontSize: 12),
                          ),
                        ),
                      );
                    });
                  }

                  final exercise = controller.displayedExercises[index];
                  return _buildExerciseCard(exercise, colors, isVi);
                },
              );
            }),
          ),
        ],
      ),
    );
  }

  /// Widget xây dựng Card hiển thị bài tập
  Widget _buildExerciseCard(
      ExerciseModel exercise, AppColors colors, bool isVi) {
    final languageCode =
        Get.find<LocalizationService>().currentLanguageCode.value;

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: colors.bgGrey0,
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: colors.borderGrey20, width: 1),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.015),
            blurRadius: 8,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Material(
        color: Colors.transparent,
        borderRadius: BorderRadius.circular(16),
        child: InkWell(
          borderRadius: BorderRadius.circular(16),
          onTap: () => Get.to(() => ExerciseDetailView(exercise: exercise)),
          child: Padding(
            padding: const EdgeInsets.all(12),
            child: Row(
              children: [
                // Ảnh Thumbnail (Tải bằng network image có fade-in)
                ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: Container(
                    width: 76,
                    height: 76,
                    color: colors.bgGrey10,
                    child: Image.asset(
                      exercise.localImage,
                      fit: BoxFit.cover,
                    ),
                  ),
                ),
                const SizedBox(width: 14),

                // Nội dung metadata
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        exercise.getName(languageCode),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          color: colors.textGrey90,
                          fontWeight: FontWeight.bold,
                          fontSize: 15,
                        ),
                      ),
                      if (exercise.nameVi != null &&
                          exercise.nameVi != exercise.name) ...[
                        const SizedBox(height: 2),
                        Text(
                          exercise.name,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                          style: TextStyle(
                            color: colors.textGrey40,
                            fontSize: 12,
                            fontStyle: FontStyle.italic,
                          ),
                        ),
                      ],
                      const SizedBox(height: 6),

                      // Tag hiển thị Target Muscle & Equipment
                      Wrap(
                        spacing: 4,
                        runSpacing: 4,
                        children: [
                          _buildMiniTag(
                            exercise.target.toUpperCase(),
                            colors.bgPrimary10,
                            colors.textPrimary70,
                          ),
                          _buildMiniTag(
                            exercise.equipment.toUpperCase(),
                            colors.bgSecondary10,
                            colors.textSecondary70,
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
                Icon(
                  Icons.arrow_forward_ios_rounded,
                  size: 14,
                  color: colors.textGrey40,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildMiniTag(String text, Color bgColor, Color textColor) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
      decoration: BoxDecoration(
        color: bgColor,
        borderRadius: BorderRadius.circular(4),
      ),
      child: Text(
        text,
        style: TextStyle(
          color: textColor,
          fontSize: 9,
          fontWeight: FontWeight.w700,
          letterSpacing: 0.5,
        ),
      ),
    );
  }

  /// Nút bộ lọc mở Bottom Sheet lựa chọn
  Widget _buildFilterPill({
    required String label,
    required RxString value,
    required List<String> options,
    required IconData icon,
    required bool isVi,
  }) {
    return Obx(() {
      final isSelected = value.value.isNotEmpty;
      final colors = AppColors.current;

      return FilterChip(
        avatar: Icon(
          icon,
          size: 16,
          color: isSelected ? colors.bgGrey0 : colors.textGrey60,
        ),
        label: Text(
          isSelected ? value.value : label,
          style: TextStyle(
            color: isSelected ? colors.bgGrey0 : colors.textGrey70,
            fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
            fontSize: 13,
          ),
        ),
        selected: isSelected,
        onSelected: (_) => _showFilterSelectionBottomSheet(
          label: label,
          selectedValue: value,
          options: options,
          isVi: isVi,
        ),
        backgroundColor: colors.bgGrey10,
        selectedColor: colors.bgPrimary50,
        checkmarkColor: colors.bgGrey0,
        shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(20),
          side: BorderSide(
            color: isSelected ? Colors.transparent : colors.borderGrey30,
            width: 1,
          ),
        ),
        showCheckmark: false,
      );
    });
  }

  /// Chip hiển thị bộ lọc đang được kích hoạt (có thể xóa nhanh)
  Widget _buildActiveFilterChip(String text, VoidCallback onClear) {
    final colors = AppColors.current;
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: colors.bgPrimary10,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: colors.borderPrimary20),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Text(
            text,
            style: TextStyle(
              color: colors.textPrimary70,
              fontSize: 11,
              fontWeight: FontWeight.w600,
            ),
          ),
          const SizedBox(width: 4),
          GestureDetector(
            onTap: onClear,
            child: Icon(
              Icons.close_rounded,
              size: 12,
              color: colors.textPrimary70,
            ),
          ),
        ],
      ),
    );
  }

  /// Bottom Sheet hiển thị danh sách các option bộ lọc để chọn
  void _showFilterSelectionBottomSheet({
    required String label,
    required RxString selectedValue,
    required List<String> options,
    required bool isVi,
  }) {
    final colors = AppColors.current;

    Get.bottomSheet(
      Container(
        constraints: BoxConstraints(
          maxHeight: Get.height * 0.7,
        ),
        decoration: BoxDecoration(
          color: colors.bgGrey0,
          borderRadius: const BorderRadius.only(
            topLeft: Radius.circular(24),
            topRight: Radius.circular(24),
          ),
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            // Thanh kéo / Drag handle
            Container(
              margin: const EdgeInsets.only(top: 12, bottom: 8),
              width: 36,
              height: 4,
              decoration: BoxDecoration(
                color: colors.bgGrey30,
                borderRadius: BorderRadius.circular(2),
              ),
            ),

            // Header Bottom Sheet
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 12),
              child: Row(
                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                children: [
                  Text(
                    '${isVi ? "Chọn" : "Select"} $label',
                    style: TextStyle(
                      color: colors.textGrey90,
                      fontWeight: FontWeight.bold,
                      fontSize: 17,
                    ),
                  ),
                  if (selectedValue.value.isNotEmpty)
                    TextButton(
                      onPressed: () {
                        selectedValue.value = '';
                        Get.back();
                      },
                      child: Text(
                        isVi ? 'Bỏ chọn' : 'Clear',
                        style: TextStyle(color: colors.textError50),
                      ),
                    ),
                ],
              ),
            ),

            const Divider(height: 1),

            // Danh sách Option cuộn mượt
            Expanded(
              child: ListView.builder(
                padding: const EdgeInsets.only(bottom: 24),
                itemCount: options.length,
                itemBuilder: (context, index) {
                  final option = options[index];
                  final isCurrent = selectedValue.value == option;

                  return ListTile(
                    contentPadding:
                        const EdgeInsets.symmetric(horizontal: 24, vertical: 4),
                    title: Text(
                      option,
                      style: TextStyle(
                        color: isCurrent
                            ? colors.textPrimary70
                            : colors.textGrey80,
                        fontWeight:
                            isCurrent ? FontWeight.bold : FontWeight.normal,
                      ),
                    ),
                    trailing: isCurrent
                        ? Icon(Icons.check_circle_rounded,
                            color: colors.bgPrimary50)
                        : null,
                    onTap: () {
                      selectedValue.value = option;
                      Get.back();
                    },
                  );
                },
              ),
            ),
          ],
        ),
      ),
      isScrollControlled: true,
      backgroundColor: Colors.transparent,
    );
  }
}
