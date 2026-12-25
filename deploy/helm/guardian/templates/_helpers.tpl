{{- define "guardian.fullname" -}}
{{- if contains .Chart.Name .Release.Name -}}
{{- .Release.Name | trunc 50 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name .Chart.Name | trunc 50 | trimSuffix "-" -}}
{{- end -}}
{{- end }}

{{/* Takes a list of the root context and the part, which is "server" or "console". */}}
{{- define "guardian.selector" -}}
{{- $root := index . 0 -}}
app.kubernetes.io/name: {{ $root.Chart.Name }}
app.kubernetes.io/instance: {{ $root.Release.Name }}
app.kubernetes.io/component: {{ index . 1 }}
{{- end }}

{{- define "guardian.labels" -}}
{{- $root := index . 0 -}}
{{ include "guardian.selector" . }}
app.kubernetes.io/version: {{ $root.Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ $root.Release.Service }}
helm.sh/chart: {{ printf "%s-%s" $root.Chart.Name $root.Chart.Version | quote }}
{{- end }}

{{- define "guardian.host" -}}
{{- (urlParse .Values.publicUrl).hostname -}}
{{- end }}

{{- define "guardian.sdkUrl" -}}
{{- .Values.sdkUrl | default (printf "http://%s-server.%s.svc:8080" (include "guardian.fullname" .) .Release.Namespace) -}}
{{- end }}

{{/* What every container of this chart may do: nothing that it does not need. */}}
{{- define "guardian.containerSecurity" -}}
allowPrivilegeEscalation: false
readOnlyRootFilesystem: true
capabilities:
  drop: [ALL]
{{- end }}

{{/* Keeps the pods of a part on different nodes, when there are enough. */}}
{{- define "guardian.spread" -}}
- maxSkew: 1
  topologyKey: kubernetes.io/hostname
  whenUnsatisfiable: ScheduleAnyway
  labelSelector:
    matchLabels:
      {{- include "guardian.selector" . | nindent 6 }}
{{- end }}
