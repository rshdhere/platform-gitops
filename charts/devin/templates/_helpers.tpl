{{- define "devin.namespace" -}}
{{- $root := index . 0 -}}
{{- $tier := index . 1 -}}
{{- $env := required "environment is required" $root.Values.environment -}}
{{- default (printf "devin-%s" $env) (get $root.Values.namespaces $tier) -}}
{{- end -}}

{{- define "devin.image" -}}
{{- $component := index . 1 -}}
{{- $image := index (index . 0).Values.images $component -}}
{{- $repo := required (printf "images.%s.repository is required" $component) $image.repository -}}
{{- $tag := required (printf "images.%s.tag is required" $component) $image.tag -}}
{{- printf "%s:%s" $repo $tag -}}
{{- end -}}

{{- define "devin.nlbAnnotations" -}}
service.beta.kubernetes.io/aws-load-balancer-type: nlb
service.beta.kubernetes.io/aws-load-balancer-scheme: internal
service.beta.kubernetes.io/aws-load-balancer-internal: "true"
service.beta.kubernetes.io/aws-load-balancer-cross-zone-load-balancing-enabled: "true"
{{- end -}}
