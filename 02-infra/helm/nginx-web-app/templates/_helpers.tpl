{{- define "nginx-web-app.name" -}}
{{- .Chart.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "nginx-web-app.fullname" -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "nginx-web-app.labels" -}}
app.kubernetes.io/name: {{ include "nginx-web-app.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version | replace "+" "_" }}
{{- end -}}

{{- define "nginx-web-app.selectorLabels" -}}
app.kubernetes.io/name: {{ include "nginx-web-app.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}

