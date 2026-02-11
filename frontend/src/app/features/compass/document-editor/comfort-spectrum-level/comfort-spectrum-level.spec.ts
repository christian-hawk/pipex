import { ComponentFixture, TestBed } from '@angular/core/testing';

import { ComfortSpectrumLevel } from './comfort-spectrum-level';

describe('ComfortSpectrumLevel', () => {
  let component: ComfortSpectrumLevel;
  let fixture: ComponentFixture<ComfortSpectrumLevel>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [ComfortSpectrumLevel]
    })
    .compileComponents();

    fixture = TestBed.createComponent(ComfortSpectrumLevel);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
