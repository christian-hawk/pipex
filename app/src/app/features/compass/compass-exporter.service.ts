import { Injectable } from '@angular/core';
import { CompassApi } from './compass.api';
import { Observable } from 'rxjs';

@Injectable({
	providedIn: 'root',
})
export class CompassExporterService {

	constructor(
		private api: CompassApi,
	) { }

	private getTypeHeader(typeString: "docx" | "xlsx" | "zip") {
		switch(typeString) {
			case "docx": return 'application/vnd.openxmlformats-officedocument.wordprocessingml.document';
			case "xlsx": return 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet';
			case "zip": return 'application/zip';
		}
	}
	private getBlob(response: any, type: string): Blob {
		let blob: Blob;
		if (response instanceof Blob) {
			blob = response;
		} else {
			blob = new Blob([response], { type });
		}
		return blob;
	}

	public downloadBlob(blob: Blob, filename: string) {
		const url = window.URL.createObjectURL(blob);
		const a = document.createElement('a');
		a.href = url;
		a.download = filename;

		// Trigger the download
		document.body.appendChild(a);
		a.click();
		document.body.removeChild(a);

		// Clean up the URL
		window.URL.revokeObjectURL(url);
	}

	private getFileName(compassId: string): string {
		return `compass_${compassId}_${new Date().toISOString().split('T')[0]}`;
	}

	exportExcel(compassId: string): Promise<boolean> {
		return new Promise((resolve, reject) => {
			this.api.exportExcel(compassId)
				.subscribe({
					next: (response: any) => {
						const blob = this.getBlob(response, this.getTypeHeader("xlsx"));
						this.downloadBlob(blob, `${this.getFileName(compassId)}.xlsx`);
						resolve(true);
					},
					error: (error) => {
						console.error('Error exporting Excel:', error);
						alert('Failed to export Excel file. Please try again.');
						reject(error);
					}
				});
		});
	}

	exportWord(compassId: string): Promise<boolean> {
		return new Promise((resolve, reject) => {
			this.api.exportWord(compassId)
				.subscribe({
					next: (response: any) => {
						const blob = this.getBlob(response, this.getTypeHeader("docx"));
						this.downloadBlob(blob, `${this.getFileName(compassId)}.docx`);
						resolve(true);
					},
					error: (error) => {
						console.error('Error exporting Word:', error);
						alert('Failed to export Word file. Please try again.');
						reject(error);
					}
			});
		});
	}

	exportBoth(compassId: string): Promise<any> {
		return new Promise((resolve, reject) => {
			this.api.exportBoth(compassId)
				.subscribe({
				next: (response: any) => {
					const blob = this.getBlob(response, this.getTypeHeader("zip"));
					this.downloadBlob(blob, `${this.getFileName(compassId)}.zip`);
					resolve(true);
				},
				error: (error) => {
					console.error('Error exporting both formats:', error);
					alert('Failed to export files. Please try again.');
					reject(error);
				}
			});
		});
	}
}
