import 'dart:typed_data';

import 'package:material_ui/material_ui.dart';

import '../../../app/theme/app_icons.dart';
import '../../../app/theme/app_spacing.dart';
import '../../assets/app_assets.dart';

/// The only way to show an image (D-025). Both constructors require alt
/// text, which screen readers announce. If an image can't be loaded (e.g.
/// an asset not delivered yet) a neutral placeholder with the same alt text
/// is shown.
class AppImage extends StatelessWidget {
  /// A bundled asset; alt text comes from the [AssetRef].
  const AppImage(
    AssetRef this.asset, {
    super.key,
    this.width,
    this.height,
    this.fit = BoxFit.contain,
    this.borderRadius = 0,
  }) : bytes = null,
       _alt = null;

  /// Image data in memory, e.g. a photo the user just took.
  const AppImage.memory(
    Uint8List this.bytes, {
    super.key,
    required String this._alt,
    this.width,
    this.height,
    this.fit = BoxFit.cover,
    this.borderRadius = 0,
  }) : asset = null;

  final AssetRef? asset;
  final Uint8List? bytes;
  final String? _alt;
  final double? width;
  final double? height;
  final BoxFit fit;
  final double borderRadius;

  String get alt => _alt ?? asset!.alt;

  @override
  Widget build(BuildContext context) {
    Widget fallback(BuildContext context, Object _, StackTrace? _) =>
        _Placeholder(alt: alt, width: width, height: height);

    final image = bytes != null
        ? Image.memory(
            bytes!,
            width: width,
            height: height,
            fit: fit,
            semanticLabel: alt,
            errorBuilder: fallback,
          )
        : Image.asset(
            asset!.path,
            width: width,
            height: height,
            fit: fit,
            semanticLabel: alt,
            errorBuilder: fallback,
          );

    return ClipRRect(
      borderRadius: BorderRadius.circular(borderRadius),
      child: image,
    );
  }
}

class _Placeholder extends StatelessWidget {
  const _Placeholder({required this.alt, this.width, this.height});

  final String alt;
  final double? width;
  final double? height;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Semantics(
      label: alt,
      image: true,
      child: Container(
        width: width,
        height: height,
        alignment: Alignment.center,
        padding: const EdgeInsets.all(AppSpacing.xs),
        color: scheme.primaryContainer,
        child: Icon(
          AppIcons.imagePlaceholder,
          color: scheme.onPrimaryContainer,
        ),
      ),
    );
  }
}
