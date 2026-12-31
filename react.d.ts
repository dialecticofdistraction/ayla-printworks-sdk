import type { ReactElement } from 'react';

export interface PrintFrameButtonProps {
  /** Original selected PNG/JPEG File or Blob. Leave empty until ready. */
  image?: Blob | null;
  /** Synthetic QA only. Never enable for customer traffic. */
  test?: boolean;
  className?: string;
}

export declare function PrintFrameButton(props: PrintFrameButtonProps): ReactElement;
