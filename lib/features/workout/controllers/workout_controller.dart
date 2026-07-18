import 'dart:convert';
import 'package:flutter/services.dart';
import 'package:get/get.dart';
import '../../../data/models/exercise_model.dart';

class WorkoutController extends GetxController {
  // Toàn bộ danh sách bài tập đã nạp
  final allExercises = <ExerciseModel>[].obs;
  
  // Danh sách bài tập sau khi lọc
  final filteredExercises = <ExerciseModel>[].obs;
  
  // Danh sách bài tập thực tế hiển thị trên giao diện (phân trang)
  final displayedExercises = <ExerciseModel>[].obs;

  // Trạng thái tải dữ liệu
  final isLoadingData = true.obs;
  final isLoadingMore = false.obs;
  final hasMore = true.obs;

  // Danh sách các bộ lọc có sẵn (được trích xuất từ dữ liệu)
  final categories = <String>[].obs;
  final targets = <String>[].obs;
  final equipments = <String>[].obs;

  // Các bộ lọc đang được chọn
  final selectedCategory = ''.obs;
  final selectedTarget = ''.obs;
  final selectedEquipment = ''.obs;
  final searchQuery = ''.obs;

  // Cấu hình phân trang
  final int _pageSize = 25;
  int _currentPage = 0;

  @override
  void onInit() {
    super.onInit();
    loadExercises();
    
    // Tự động kích hoạt lọc khi bất kỳ bộ lọc hoặc ô tìm kiếm thay đổi
    ever(selectedCategory, (_) => _applyFilters());
    ever(selectedTarget, (_) => _applyFilters());
    ever(selectedEquipment, (_) => _applyFilters());
    ever(searchQuery, (_) => _applyFilters());
  }

  /// Nạp dữ liệu từ file assets/data/exercises.json
  Future<void> loadExercises() async {
    try {
      isLoadingData.value = true;
      final String jsonString = await rootBundle.loadString('assets/data/exercises.json');
      final List<dynamic> jsonList = json.decode(jsonString);
      
      final parsed = jsonList.map((e) => ExerciseModel.fromJson(e)).toList();
      allExercises.assignAll(parsed);

      // Trích xuất danh sách các giá trị phân loại để hiển thị lên Filter Chips
      _extractFilterOptions();
      
      // Áp dụng lọc ban đầu
      _applyFilters();
    } catch (e) {
      Get.log("Lỗi nạp bài tập: $e");
    } finally {
      isLoadingData.value = false;
    }
  }

  /// Trích xuất danh mục, cơ nhắm mục tiêu, thiết bị từ dữ liệu
  void _extractFilterOptions() {
    final catSet = <String>{};
    final targetSet = <String>{};
    final equipSet = <String>{};

    for (var ex in allExercises) {
      if (ex.category.isNotEmpty) catSet.add(ex.category);
      if (ex.target.isNotEmpty) targetSet.add(ex.target);
      if (ex.equipment.isNotEmpty) equipSet.add(ex.equipment);
    }

    // Sắp xếp theo bảng chữ cái
    categories.assignAll(catSet.toList()..sort());
    targets.assignAll(targetSet.toList()..sort());
    equipments.assignAll(equipSet.toList()..sort());
  }

  /// Áp dụng các bộ lọc tìm kiếm
  void _applyFilters() {
    List<ExerciseModel> result = allExercises;

    // Tìm kiếm theo tên (hỗ trợ cả Tiếng Anh và Tiếng Việt)
    final query = searchQuery.value.trim().toLowerCase();
    if (query.isNotEmpty) {
      result = result.where((ex) {
        final nameEn = ex.name.toLowerCase();
        final nameVi = (ex.nameVi ?? '').toLowerCase();
        return nameEn.contains(query) || nameVi.contains(query);
      }).toList();
    }

    // Lọc theo Category (Nhóm cơ chính/Loại hình)
    if (selectedCategory.value.isNotEmpty) {
      result = result.where((ex) => ex.category == selectedCategory.value).toList();
    }

    // Lọc theo Target (Cơ mục tiêu chi tiết)
    if (selectedTarget.value.isNotEmpty) {
      result = result.where((ex) => ex.target == selectedTarget.value).toList();
    }

    // Lọc theo Equipment (Thiết bị)
    if (selectedEquipment.value.isNotEmpty) {
      result = result.where((ex) => ex.equipment == selectedEquipment.value).toList();
    }

    filteredExercises.assignAll(result);
    
    // Reset phân trang
    _currentPage = 0;
    hasMore.value = true;
    displayedExercises.clear();
    
    loadMoreExercises();
  }

  /// Phân trang: Tải thêm bài tập khi cuộn xuống
  void loadMoreExercises() {
    if (isLoadingMore.value || !hasMore.value) return;

    isLoadingMore.value = true;
    
    final int start = _currentPage * _pageSize;
    final int end = start + _pageSize;

    if (start >= filteredExercises.length) {
      hasMore.value = false;
      isLoadingMore.value = false;
      return;
    }

    final int limit = end > filteredExercises.length ? filteredExercises.length : end;
    final nextBatch = filteredExercises.sublist(start, limit);
    
    displayedExercises.addAll(nextBatch);
    _currentPage++;
    
    if (limit >= filteredExercises.length) {
      hasMore.value = false;
    }
    
    isLoadingMore.value = false;
  }

  /// Reset toàn bộ bộ lọc
  void resetFilters() {
    searchQuery.value = '';
    selectedCategory.value = '';
    selectedTarget.value = '';
    selectedEquipment.value = '';
  }
}
