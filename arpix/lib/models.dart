class PoseSuggestion {
  final String id;
  final String name;
  final String category;
  final String style;
  final String instructions;
  final String cameraAngle;
  final String difficulty;
  final String ghostImageUrl;
  final double? relevanceScore;

  PoseSuggestion({
    required this.id,
    required this.name,
    required this.category,
    required this.style,
    required this.instructions,
    required this.cameraAngle,
    required this.difficulty,
    required this.ghostImageUrl,
    this.relevanceScore,
  });

  factory PoseSuggestion.fromJson(Map<String, dynamic> j) => PoseSuggestion(
        id: j['id'] ?? '',
        name: j['name'] ?? '',
        category: j['category'] ?? 'solo',
        style: j['style'] ?? 'cool',
        instructions: j['instructions'] ?? '',
        cameraAngle: j['camera_angle'] ?? '',
        difficulty: j['difficulty'] ?? 'easy',
        ghostImageUrl: j['ghost_image_url'] ?? '',
        relevanceScore: (j['relevance_score'] as num?)?.toDouble(),
      );
}

class SceneResult {
  final String sceneType;
  final double confidence;
  final List<PoseSuggestion> poses;

  SceneResult({
    required this.sceneType,
    required this.confidence,
    required this.poses,
  });

  factory SceneResult.fromRecommendJson(Map<String, dynamic> j) => SceneResult(
        sceneType: j['scene_type'] ?? 'generic',
        confidence: (j['confidence'] as num?)?.toDouble() ?? 0.0,
        poses: (j['recommended_poses'] as List<dynamic>? ?? [])
            .map((e) => PoseSuggestion.fromJson(e as Map<String, dynamic>))
            .toList(),
      );
}
