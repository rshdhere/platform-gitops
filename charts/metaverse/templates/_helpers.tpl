{{- define "metaverse.namespace" -}}
{{- $env := required "environment is required" .Values.environment -}}
{{- default (printf "metaverse-%s" $env) .Values.namespace -}}
{{- end -}}

{{- define "metaverse.image" -}}
{{- $component := index . 1 -}}
{{- $image := index (index . 0).Values.images $component -}}
{{- $repo := required (printf "images.%s.repository is required" $component) $image.repository -}}
{{- $tag := required (printf "images.%s.tag is required" $component) $image.tag -}}
{{- printf "%s:%s" $repo $tag -}}
{{- end -}}
