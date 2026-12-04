import { useState } from 'react';
import { ApiError, type ShapeData } from '../api';
import { useEditor } from '../context';
import { SHAPE_LABEL, makeKey } from '../graph';
import { t } from '../i18n';
import { Modal } from './Modal';
import { ShapeIconPicker } from './ShapeIconPicker';

interface FieldsProps {
  value: ShapeData;
  onChange: (value: ShapeData) => void;
  disabled?: boolean;
}

export function shapeUrlValid(url: string | undefined): boolean {
  return !url || /^https?:\/\/\S+$/i.test(url.trim());
}

/** Name, icon, color, URL and description of a shape (used by the "new shape" dialog and the node panel). */
export function ShapeFields({ value, onChange, disabled }: FieldsProps) {
  const set = (patch: Partial<ShapeData>) => onChange({ ...value, ...patch });
  const urlValid = shapeUrlValid(value.web_url);
  return (
    <>
      <div className="mb-3">
        <label className="form-label" htmlFor="nsc-shape-name">{t('Name')}</label>
        <input
          id="nsc-shape-name"
          className="form-control"
          placeholder={t('e.g. Internet, Epic Hosting, Operator PCs')}
          value={value.name ?? ''}
          maxLength={100}
          autoFocus
          disabled={disabled}
          onChange={(e) => set({ name: e.target.value })}
        />
      </div>
      <div className="mb-3">
        <span className="form-label d-block">{t('Icon')}</span>
        <ShapeIconPicker value={value.icon ?? ''} color={value.color} disabled={disabled} onChange={(icon) => set({ icon })} />
      </div>
      <div className="mb-3">
        <span className="form-label d-block">{t('Style')}</span>
        <div className="btn-group btn-group-sm" role="radiogroup">
          {([['card', 'Card', 'mdi-card-outline'], ['icon', 'Large icon', 'mdi-image-outline']] as const).map(([v, label, icon]) => (
            <button
              key={v}
              type="button"
              role="radio"
              aria-checked={(value.style || 'card') === v}
              className={`btn btn-outline-secondary${(value.style || 'card') === v ? ' active' : ''}`}
              disabled={disabled}
              onClick={() => set({ style: v })}
            >
              <i className={`mdi ${icon}`} /> {t(label)}
            </button>
          ))}
        </div>
      </div>
      <div className="mb-3">
        <span className="form-label d-block">{t('Color')} <span className="text-muted">({t('optional')})</span></span>
        <div className="d-flex align-items-center gap-2">
          <input
            type="color"
            className="form-control form-control-color"
            value={`#${value.color || '607d8b'}`}
            disabled={disabled}
            onChange={(e) => set({ color: e.target.value.slice(1).toLowerCase() })}
          />
          {value.color ? (
            <button type="button" className="btn btn-sm btn-ghost-secondary" disabled={disabled} onClick={() => set({ color: '' })}>
              {t('Use default')}
            </button>
          ) : (
            <span className="text-muted small">{t('Default: brand color or theme color')}</span>
          )}
        </div>
      </div>
      <div className="mb-3">
        <label className="form-label" htmlFor="nsc-shape-url">URL <span className="text-muted">({t('optional')})</span></label>
        <input
          id="nsc-shape-url"
          type="url"
          className={`form-control${urlValid ? '' : ' is-invalid'}`}
          placeholder="https://status.example.com"
          value={value.web_url ?? ''}
          maxLength={200}
          disabled={disabled}
          onChange={(e) => set({ web_url: e.target.value })}
        />
        {!urlValid && <div className="invalid-feedback">{t('Please start with http:// or https://.')}</div>}
      </div>
      <div>
        <label className="form-label" htmlFor="nsc-shape-description">{t('Description')} <span className="text-muted">({t('optional')})</span></label>
        <input
          id="nsc-shape-description"
          className="form-control"
          value={value.description ?? ''}
          maxLength={200}
          disabled={disabled}
          onChange={(e) => set({ description: e.target.value })}
        />
      </div>
      <fieldset className="mt-3">
        <legend className="form-label mb-1">
          <i className="mdi mdi-docker" /> Docker <span className="text-muted">({t('optional')})</span>
        </legend>
        <div className="form-text mt-0 mb-2">
          {t('Bind the shape to a Docker Compose service: it then shows how many of its containers run, live from netbox-docker-plugin.')}
        </div>
        <div className="mb-2">
          <label className="form-label" htmlFor="nsc-shape-compose-service">{t('Compose service')}</label>
          <input
            id="nsc-shape-compose-service"
            className="form-control font-monospace"
            placeholder="windmill_worker"
            value={value.compose_service ?? ''}
            maxLength={100}
            disabled={disabled}
            onChange={(e) => set({ compose_service: e.target.value })}
          />
        </div>
        <div className="row g-2">
          <div className="col">
            <label className="form-label" htmlFor="nsc-shape-docker-host">{t('Docker host')}</label>
            <input
              id="nsc-shape-docker-host"
              className="form-control"
              placeholder={t('any host')}
              value={value.docker_host ?? ''}
              maxLength={100}
              disabled={disabled}
              onChange={(e) => set({ docker_host: e.target.value })}
            />
          </div>
          <div className="col">
            <label className="form-label" htmlFor="nsc-shape-compose-project">{t('Compose project')}</label>
            <input
              id="nsc-shape-compose-project"
              className="form-control"
              placeholder={t('any project')}
              value={value.compose_project ?? ''}
              maxLength={100}
              disabled={disabled}
              onChange={(e) => set({ compose_project: e.target.value })}
            />
          </div>
        </div>
        {!dockerValid(value) && <div className="text-danger small mt-1">{t('Set the Compose service to bind the shape to Docker.')}</div>}
      </fieldset>
    </>
  );
}

/** Host or project without a service is not a binding (the server refuses it too). */
export function dockerValid(value: ShapeData): boolean {
  const filled = (v: string | undefined) => (v ?? '').trim() !== '';
  return filled(value.compose_service) || (!filled(value.docker_host) && !filled(value.compose_project));
}

export function cleanShape(value: ShapeData): ShapeData {
  return {
    name: (value.name ?? '').trim(),
    icon: value.icon ?? '',
    color: value.color ?? '',
    style: value.style || 'card',
    web_url: (value.web_url ?? '').trim(),
    description: (value.description ?? '').trim(),
    docker_host: (value.docker_host ?? '').trim(),
    compose_project: (value.compose_project ?? '').trim(),
    compose_service: (value.compose_service ?? '').trim(),
  };
}

interface Props {
  onClose: () => void;
  onCreated: (shapeKey: string) => void;
}

export function NewShapeModal({ onClose, onCreated }: Props) {
  const { api } = useEditor();
  const [shape, setShape] = useState<ShapeData>({
    name: '', icon: '', color: '', style: 'card', web_url: '', description: '',
    docker_host: '', compose_project: '', compose_service: '',
  });
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const valid = (shape.name ?? '').trim() !== '' && shapeUrlValid(shape.web_url) && dockerValid(shape);

  const submit = async () => {
    if (!valid) return;
    setBusy(true);
    setError(null);
    try {
      const created = await api.createShape(cleanShape(shape));
      onCreated(makeKey(SHAPE_LABEL, created.id));
    } catch (e) {
      setError(e instanceof ApiError ? e.message : String(e));
      setBusy(false);
    }
  };

  return (
    <Modal
      title={t('New shape')}
      icon="mdi-shape-outline"
      subtitle={t('A box for something that is not in NetBox: a cloud, the internet, PCs, a camera, a SaaS vendor. It can be reused on other canvases and connected like any object.')}
      size="lg"
      onClose={onClose}
      footer={(
        <>
          <button type="button" className="btn btn-outline-secondary" onClick={onClose}>{t('Cancel')}</button>
          <button type="button" className="btn btn-primary" disabled={!valid || busy} onClick={submit}>
            <i className="mdi mdi-check" /> {busy ? t('Saving…') : t('Create shape')}
          </button>
        </>
      )}
    >
      <ShapeFields value={shape} onChange={setShape} disabled={busy} />
      {error && <div className="alert alert-danger mt-3 mb-0">{error}</div>}
    </Modal>
  );
}
