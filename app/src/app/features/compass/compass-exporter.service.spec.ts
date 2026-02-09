import { TestBed } from '@angular/core/testing';

import { CompassExporterService } from './compass-exporter.service';

describe('CompassExporterService', () => {
  let service: CompassExporterService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(CompassExporterService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });
});
