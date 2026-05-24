import 'dart:async';
import 'dart:io';
import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart';
import 'dart:convert';
import 'api_config.dart';
import 'models.dart';

class CameraScreen extends StatefulWidget {
  const CameraScreen({super.key});
  @override
  State<CameraScreen> createState() => _CameraScreenState();
}

class _CameraScreenState extends State<CameraScreen>
    with WidgetsBindingObserver {
  CameraController? _cam;
  bool _cameraReady = false;
  bool _detecting = false;
  bool _capturing = false;
  bool _connected = false;
  String _category = 'all';
  SceneResult? _lastResult;
  PoseSuggestion? _selectedPose;
  Timer? _detectTimer;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _initCamera();
  }

  Future<void> _initCamera() async {
    await Future.delayed(const Duration(milliseconds: 500));

    final cameras = await availableCameras();
    if (cameras.isEmpty) return;

    final cam = cameras.firstWhere(
      (c) => c.lensDirection == CameraLensDirection.back,
      orElse: () => cameras.first,
    );

    final ctrl = CameraController(
      cam,
      ResolutionPreset.medium,
      enableAudio: false,
    );

    try {
      await ctrl.initialize();
    } catch (e) {
      debugPrint('Camera init error: $e');
      return;
    }

    if (!mounted) return;

    setState(() {
      _cam = ctrl;
      _cameraReady = true;
    });

    // Start periodic scene detection using takePicture (stable on Android 16)
    _startDetectionTimer();
  }

  void _startDetectionTimer() {
    _detectTimer?.cancel();
    _detectTimer = Timer.periodic(
      Duration(milliseconds: ApiConfig.sceneDetectIntervalMs),
      (_) => _detectScene(),
    );
  }

  Future<void> _detectScene() async {
    if (_detecting || _capturing || _cam == null || !_cameraReady) return;
    _detecting = true;

    try {
      final xfile = await _cam!.takePicture();
      final bytes = await File(xfile.path).readAsBytes();
      // Delete temp file
      await File(xfile.path).delete().catchError((_) {});

      final uri = Uri.parse(
          '${ApiConfig.baseUrl}/recommend-poses?category=$_category&top_k=5');
      final request = http.MultipartRequest('POST', uri)
        ..files.add(http.MultipartFile.fromBytes(
          'file',
          bytes,
          filename: 'frame.jpg',
          contentType: MediaType('image', 'jpeg'),
        ));

      final response = await request
          .send()
          .timeout(Duration(milliseconds: ApiConfig.requestTimeoutMs));

      if (response.statusCode == 200) {
        final body = await response.stream.bytesToString();
        final json = jsonDecode(body) as Map<String, dynamic>;
        final result = SceneResult.fromRecommendJson(json);
        if (mounted) {
          setState(() {
            _connected = true;
            _lastResult = result;
            // Auto select first pose only if nothing selected yet
            if (_selectedPose == null && result.poses.isNotEmpty) {
              _selectedPose = result.poses.first;
            }
          });
        }
      }
    } catch (e) {
      debugPrint('Detect error: $e');
      if (mounted) setState(() => _connected = false);
    } finally {
      _detecting = false;
    }
  }

  Future<void> _capture() async {
    if (_cam == null || !_cameraReady || _capturing) return;
    _capturing = true;
    _detectTimer?.cancel();

    try {
      await Future.delayed(const Duration(milliseconds: 200));
      final photo = await _cam!.takePicture();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('📸 Photo saved!'),
            backgroundColor: Colors.green,
            duration: const Duration(seconds: 2),
          ),
        );
      }
      debugPrint('Photo saved: ${photo.path}');
    } catch (e) {
      debugPrint('Capture error: $e');
    } finally {
      _capturing = false;
      _startDetectionTimer();
    }
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.inactive) {
      _detectTimer?.cancel();
      _cam?.dispose();
      _cam = null;
      if (mounted) setState(() => _cameraReady = false);
    } else if (state == AppLifecycleState.resumed) {
      _initCamera();
    }
  }

  @override
  void dispose() {
    _detectTimer?.cancel();
    _cam?.dispose();
    WidgetsBinding.instance.removeObserver(this);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,
      body: Stack(
        fit: StackFit.expand,
        children: [
          // ① Camera preview
          if (_cameraReady && _cam != null)
            CameraPreview(_cam!)
          else
            const Center(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  CircularProgressIndicator(color: Colors.white),
                  SizedBox(height: 16),
                  Text('Starting camera...',
                      style: TextStyle(color: Colors.white54)),
                ],
              ),
            ),

          // ② Ghost overlay on camera
          if (_selectedPose != null && _cameraReady)
            Positioned.fill(
              child: IgnorePointer(
                child: Center(
                  child: Opacity(
                    opacity: 0.5,
                    child: Image.network(
                      _selectedPose!.ghostImageUrl,
                      fit: BoxFit.contain,
                      loadingBuilder: (_, child, progress) {
                        if (progress == null) return child;
                        return const SizedBox.shrink();
                      },
                      errorBuilder: (_, error, __) {
                        debugPrint(
                            'Ghost image error: $error for ${_selectedPose!.ghostImageUrl}');
                        return const SizedBox.shrink();
                      },
                    ),
                  ),
                ),
              ),
            ),

          // ③ Top bar
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            child: _buildTopBar(),
          ),

          // ④ Bottom panel
          Positioned(
            bottom: 0,
            left: 0,
            right: 0,
            child: _buildBottomPanel(),
          ),

          // ⑤ Detecting indicator
          if (_detecting)
            Positioned(
              top: MediaQuery.of(context).padding.top + 60,
              right: 16,
              child: Container(
                padding: const EdgeInsets.all(6),
                decoration: BoxDecoration(
                  color: Colors.black54,
                  borderRadius: BorderRadius.circular(12),
                ),
                child: const Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    SizedBox(
                      width: 10,
                      height: 10,
                      child: CircularProgressIndicator(
                          color: Colors.white, strokeWidth: 2),
                    ),
                    SizedBox(width: 6),
                    Text('Analyzing...',
                        style: TextStyle(color: Colors.white, fontSize: 10)),
                  ],
                ),
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildTopBar() {
    final scene = _lastResult?.sceneType ?? '—';
    final conf = _lastResult != null
        ? ' ${(_lastResult!.confidence * 100).toInt()}%'
        : '';

    return Container(
      padding: EdgeInsets.only(
        top: MediaQuery.of(context).padding.top + 8,
        left: 16,
        right: 16,
        bottom: 12,
      ),
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Colors.black87, Colors.transparent],
        ),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
            decoration: BoxDecoration(
              color: _connected
                  ? Colors.blue.withOpacity(0.85)
                  : Colors.red.withOpacity(0.85),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Text(
              _connected ? '📍 $scene$conf' : '⚠ No connection',
              style: const TextStyle(
                  color: Colors.white,
                  fontSize: 13,
                  fontWeight: FontWeight.bold),
            ),
          ),
          const Spacer(),
          _CategoryToggle(
            value: _category,
            onChanged: (v) => setState(() {
              _category = v;
              _selectedPose = null;
            }),
          ),
        ],
      ),
    );
  }

  Widget _buildBottomPanel() {
    return Container(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.bottomCenter,
          end: Alignment.topCenter,
          colors: [Colors.black, Colors.black87, Colors.transparent],
        ),
      ),
      padding: EdgeInsets.only(
        bottom: MediaQuery.of(context).padding.bottom + 16,
        top: 20,
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          // Selected pose name + instructions
          if (_selectedPose != null)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
              child: Column(
                children: [
                  Text(
                    _selectedPose!.name,
                    style: const TextStyle(
                        color: Colors.white,
                        fontSize: 14,
                        fontWeight: FontWeight.bold),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    _selectedPose!.instructions,
                    style: const TextStyle(color: Colors.white70, fontSize: 11),
                    textAlign: TextAlign.center,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                ],
              ),
            ),

          const SizedBox(height: 8),

          // Pose cards
          if (_lastResult != null && _lastResult!.poses.isNotEmpty)
            SizedBox(
              height: 80,
              child: ListView.builder(
                scrollDirection: Axis.horizontal,
                padding: const EdgeInsets.symmetric(horizontal: 12),
                itemCount: _lastResult!.poses.length,
                itemBuilder: (_, i) {
                  final pose = _lastResult!.poses[i];
                  final selected = pose.id == _selectedPose?.id;
                  return _PoseCard(
                    pose: pose,
                    selected: selected,
                    onTap: () => setState(() => _selectedPose = pose),
                  );
                },
              ),
            )
          else
            const Padding(
              padding: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
              child: Text(
                'Point camera at a location to get pose suggestions',
                style: TextStyle(color: Colors.white54, fontSize: 13),
                textAlign: TextAlign.center,
              ),
            ),

          const SizedBox(height: 16),

          // Capture button
          GestureDetector(
            onTap: _capture,
            child: Container(
              width: 72,
              height: 72,
              decoration: BoxDecoration(
                shape: BoxShape.circle,
                border: Border.all(color: Colors.white, width: 4),
                color: _capturing ? Colors.white38 : Colors.white24,
              ),
              child: Icon(
                _capturing ? Icons.hourglass_top : Icons.camera_alt,
                color: Colors.white,
                size: 32,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

// ── Widgets ───────────────────────────────────────────────────────────────────

class _CategoryToggle extends StatelessWidget {
  final String value;
  final ValueChanged<String> onChanged;
  const _CategoryToggle({required this.value, required this.onChanged});

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: Colors.black54,
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: ['all', 'solo', 'couple'].map((cat) {
          final sel = cat == value;
          return GestureDetector(
            onTap: () => onChanged(cat),
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
              decoration: BoxDecoration(
                color: sel ? Colors.blue : Colors.transparent,
                borderRadius: BorderRadius.circular(20),
              ),
              child: Text(
                cat,
                style: TextStyle(
                  color: sel ? Colors.white : Colors.white60,
                  fontSize: 12,
                  fontWeight: sel ? FontWeight.bold : FontWeight.normal,
                ),
              ),
            ),
          );
        }).toList(),
      ),
    );
  }
}

class _PoseCard extends StatelessWidget {
  final PoseSuggestion pose;
  final bool selected;
  final VoidCallback onTap;
  const _PoseCard(
      {required this.pose, required this.selected, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        width: 110,
        margin: const EdgeInsets.symmetric(horizontal: 5),
        padding: const EdgeInsets.all(8),
        decoration: BoxDecoration(
          color: selected
              ? Colors.blue.withOpacity(0.8)
              : Colors.black.withOpacity(0.6),
          borderRadius: BorderRadius.circular(12),
          border: Border.all(
            color: selected ? Colors.blue : Colors.white24,
            width: selected ? 2 : 1,
          ),
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(
              pose.name,
              style: const TextStyle(
                  color: Colors.white,
                  fontSize: 11,
                  fontWeight: FontWeight.bold),
              textAlign: TextAlign.center,
              maxLines: 2,
              overflow: TextOverflow.ellipsis,
            ),
            const SizedBox(height: 4),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 5, vertical: 2),
              decoration: BoxDecoration(
                color: pose.category == 'couple'
                    ? Colors.purple.withOpacity(0.6)
                    : Colors.green.withOpacity(0.6),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                pose.category,
                style: const TextStyle(color: Colors.white, fontSize: 9),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
