import 'dart:async';
import 'package:get/get.dart';
import '../../../core/base/base_controller.dart';
import '../../../routes/app_routes.dart';


class SplashController extends BaseController {
  @override
  void onInit() {
    super.onInit();
    _startSplashDelay();
  }

  void _startSplashDelay() {
    Timer(const Duration(seconds: 2), () {
      Get.offAllNamed(Routes.workout);
    });
  }
}

