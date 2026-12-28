export type Product = 'frame' | 'print' | 'mini' | 'magazine';
export type PrintFiles = Blob | Blob[];
export declare const PRINTWORKS_ORIGIN: string;
export declare const version: '0.1.0';
export declare function printworksUrl(product?: Product): string;
export declare function openPrintworks(options: {product?: Product; test?: boolean; files: PrintFiles | (() => PrintFiles | Promise<PrintFiles>)}): Promise<{status:'preview-imported';product: Product}>;
